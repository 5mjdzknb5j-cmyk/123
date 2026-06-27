-- 010: orders 表增加 parent_order_id

DROP PROCEDURE IF EXISTS _add_col;
DELIMITER //
CREATE PROCEDURE _add_col()
BEGIN
  IF NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='orders' AND COLUMN_NAME='parent_order_id') THEN
    ALTER TABLE orders ADD COLUMN parent_order_id INT NULL;
  END IF;
END //
DELIMITER ;
CALL _add_col();
DROP PROCEDURE IF EXISTS _add_col;
