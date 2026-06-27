#!/usr/bin/env python3
"""Smoke, security-boundary, and stability tests for the Fanshifu order flow.

Usage:
  python3 scripts/qa_order_flow_test.py --base-url http://127.0.0.1:8010

The script intentionally talks to a running test backend. Use a copied SQLite DB
or other disposable database so order creation and coupon use do not affect real
orders.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import random
import string
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any


ADMIN_USER = "admin"
ADMIN_PASSWORD = "fanshifu2026"


@dataclass
class Result:
    name: str
    ok: bool
    detail: str = ""


class ApiClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
        token: str | None = None,
        timeout: int = 15,
    ) -> tuple[int, Any]:
        data = None
        headers = {"Accept": "application/json"}
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            headers=headers,
            method=method.upper(),
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                text = resp.read().decode("utf-8")
                return resp.status, json.loads(text) if text else None
        except urllib.error.HTTPError as exc:
            text = exc.read().decode("utf-8")
            try:
                parsed = json.loads(text) if text else None
            except json.JSONDecodeError:
                parsed = text
            if isinstance(parsed, dict):
                return exc.code, parsed
            return exc.code, {"ok": False, "msg": str(parsed)}
        except urllib.error.URLError as exc:
            return 0, {"ok": False, "msg": str(exc)}


def suffix() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


def make_order_payload(plan_code: str, cycle_id: int, pay_method: str = "transfer", **extra: Any) -> dict[str, Any]:
    marker = suffix()
    payload = {
        "plan_code": plan_code,
        "cycle_id": cycle_id,
        "customer_name": f"QA测试{marker}",
        "phone": f"0490{random.randint(100000, 999999)}",
        "wechat": f"qa_{marker.lower()}",
        "suburb": "Parramatta",
        "address": f"{random.randint(1, 99)} George St, Parramatta NSW 2150",
        "delivery_note": "QA自动化测试订单",
        "postcode": "2150",
        "state": "NSW",
        "country": "Australia",
        "drink_choice": "water",
        "pay_method": pay_method,
        "email": f"qa-{marker.lower()}@example.com",
    }
    payload.update(extra)
    return payload


def expect(name: str, condition: bool, detail: str = "") -> Result:
    return Result(name, bool(condition), detail)


def run(base_url: str) -> list[Result]:
    client = ApiClient(base_url)
    results: list[Result] = []

    status, config = client.request("GET", "/api/config")
    results.append(expect("public config loads", status == 200 and config.get("ok") is True, str(config)[:160]))

    status, plans = client.request("GET", "/api/plans")
    results.append(expect("plans API loads", status == 200 and plans.get("ok") is True and len(plans.get("data", [])) >= 2, str(plans)[:160]))

    status, weekly_cycles = client.request("GET", "/api/cycles?plan=weekly")
    status_m, monthly_cycles = client.request("GET", "/api/cycles?plan=monthly")
    weekly_cycle = (weekly_cycles.get("data") or [])[0]
    monthly_cycle = (monthly_cycles.get("data") or [])[0]
    results.append(expect("cycles API exposes weekly/monthly", bool(weekly_cycle and monthly_cycle), f"{weekly_cycle=} {monthly_cycle=}"))

    status, menus = client.request("GET", "/api/menus")
    results.append(expect("menus API loads", status == 200 and menus.get("ok") is True, str(menus)[:160]))

    status, areas = client.request("GET", "/api/delivery-areas")
    results.append(expect("delivery areas API loads", status == 200 and areas.get("ok") is True, str(areas)[:160]))

    status, admin_login = client.request("POST", "/api/admin/login", {"username": ADMIN_USER, "password": ADMIN_PASSWORD})
    token = (admin_login.get("data") or {}).get("token") if isinstance(admin_login, dict) else None
    results.append(expect("admin login succeeds", status == 200 and admin_login.get("ok") is True and bool(token), str(admin_login)[:160]))

    status, unauth_orders = client.request("GET", "/api/admin/orders")
    results.append(expect("admin orders rejects anonymous", status in (401, 403), f"status={status}, body={unauth_orders}"))

    good_payload = make_order_payload("weekly", weekly_cycle["id"])
    tampered_payload = {**good_payload, "amount": 1, "original_amount": 1, "discount": 999}
    status, order_resp = client.request("POST", "/api/orders", tampered_payload)
    order_data = (order_resp.get("data") or {}) if isinstance(order_resp, dict) else {}
    order_no = order_data.get("order_no")
    results.append(expect(
        "valid weekly order succeeds and ignores client-side price tampering",
        status == 200 and isinstance(order_resp, dict) and order_resp.get("ok") is True and float(order_data.get("amount")) == 140.0 and bool(order_no),
        str(order_resp)[:240],
    ))

    bad_phone = make_order_payload("weekly", weekly_cycle["id"], phone="12345")
    status, resp = client.request("POST", "/api/orders", bad_phone)
    results.append(expect("invalid phone is rejected", status in (200, 422) and isinstance(resp, dict) and (resp.get("ok") is False or "detail" in resp), str(resp)[:200]))

    missing_postcode = make_order_payload("weekly", weekly_cycle["id"], postcode="")
    status, resp = client.request("POST", "/api/orders", missing_postcode)
    results.append(expect("missing postcode is rejected", status == 200 and resp.get("ok") is False, str(resp)[:200]))

    mismatch = make_order_payload("weekly", monthly_cycle["id"])
    status, resp = client.request("POST", "/api/orders", mismatch)
    results.append(expect("weekly plan cannot use monthly cycle id", status == 200 and resp.get("ok") is False, str(resp)[:200]))

    bad_pay = make_order_payload("weekly", weekly_cycle["id"], pay_method="evil_pay_method")
    status, resp = client.request("POST", "/api/orders", bad_pay)
    results.append(expect("unknown pay method is rejected", status == 200 and resp.get("ok") is False, str(resp)[:200]))

    nonexistent_plan = make_order_payload("not-a-plan", weekly_cycle["id"])
    status, resp = client.request("POST", "/api/orders", nonexistent_plan)
    results.append(expect("unknown plan is rejected", status == 200 and resp.get("ok") is False, str(resp)[:200]))

    oversized = make_order_payload("weekly", weekly_cycle["id"], address="A" * 1000)
    status, resp = client.request("POST", "/api/orders", oversized)
    results.append(expect("oversized address is rejected", status == 422, str(resp)[:240]))

    xss_payload = make_order_payload("weekly", weekly_cycle["id"], customer_name="<script>alert(1)</script>")
    status, resp = client.request("POST", "/api/orders", xss_payload)
    results.append(expect("script-like customer name does not crash order API", status == 200 and resp.get("ok") is True, str(resp)[:200]))

    if token:
        status, resp = client.request("GET", "/api/admin/orders", token=token)
        orders = resp.get("data") or []
        created = next((row for row in orders if row.get("order_no") == order_no), None)
        results.append(expect("admin can see newly created order", status == 200 and resp.get("ok") is True and bool(created), str(resp)[:240]))

        encoded_injection = urllib.parse.quote("' OR 1=1 --")
        status, resp = client.request("GET", f"/api/admin/orders?search={encoded_injection}", token=token)
        results.append(expect("admin order search SQL injection probe does not 500", status == 200 and resp.get("ok") is True, str(resp)[:240]))

        if created:
            status, resp = client.request("PATCH", f"/api/admin/orders/{created['id']}", {"status": "active"}, token=token)
            results.append(expect("admin can activate order", status == 200 and resp.get("ok") is True, str(resp)[:200]))

        status, resp = client.request(
            "POST",
            "/api/admin/redeem-codes",
            {"code": f"QA-OVER-{suffix()}", "type": "discount", "amount": 999, "applies_to": "weekly", "max_use": 1},
            token=token,
        )
        results.append(expect("admin cannot create discount above weekly plan price", status == 200 and resp.get("ok") is False, str(resp)[:200]))

        discount_code = f"QA-DISC-{suffix()}"
        status, resp = client.request(
            "POST",
            "/api/admin/redeem-codes",
            {"code": discount_code, "type": "discount", "amount": 20, "applies_to": "weekly", "max_use": 1},
            token=token,
        )
        results.append(expect("admin can create valid discount coupon", status == 200 and resp.get("ok") is True, str(resp)[:200]))

        status, resp = client.request("POST", "/api/redeem/validate", {"code": discount_code, "plan_code": "weekly", "amount": 140})
        results.append(expect("public coupon validate returns paid discount", status == 200 and resp.get("ok") is True and (resp.get("data") or {}).get("discount") == 20.0, str(resp)[:200]))

    same_payload = make_order_payload("weekly", weekly_cycle["id"])
    status1, first = client.request("POST", "/api/orders", same_payload)
    status2, second = client.request("POST", "/api/orders", same_payload)
    duplicated = first.get("ok") is True and second.get("ok") is True and (first.get("data") or {}).get("order_no") != (second.get("data") or {}).get("order_no")
    results.append(expect(
        "duplicate submit with identical payload is not idempotent",
        not duplicated,
        "BUG: identical payload created two orders" if duplicated else f"{status1=}, {status2=}",
    ))

    def submit_one(_: int) -> bool:
        payload = make_order_payload("weekly", weekly_cycle["id"])
        status, resp = client.request("POST", "/api/orders", payload, timeout=20)
        return status == 200 and isinstance(resp, dict) and resp.get("ok") is True

    start = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        concurrent_results = list(pool.map(submit_one, range(100)))
    elapsed = time.time() - start
    results.append(expect(
        "100 concurrent/continuous orders complete without 500",
        all(concurrent_results),
        f"{sum(concurrent_results)}/100 ok in {elapsed:.1f}s",
    ))

    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8002")
    args = parser.parse_args()

    results = run(args.base_url)
    failed = [r for r in results if not r.ok]
    for r in results:
        mark = "PASS" if r.ok else "FAIL"
        print(f"{mark} {r.name}")
        if r.detail:
            print(f"     {r.detail}")
    print(f"\nSummary: {len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
