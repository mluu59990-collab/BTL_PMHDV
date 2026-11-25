-- Một sổ thu/hoàn: ghi trực tiếp theo đơn mua hoặc đơn vận chuyển độc lập.
USE cms_logistics;
DELIMITER $$

DROP PROCEDURE IF EXISTS sp_money_actor$$
CREATE PROCEDURE sp_money_actor(IN p_actor BIGINT,IN p_write BOOLEAN,OUT p_role VARCHAR(20))
BEGIN
    SELECT vai_tro INTO p_role FROM nguoi_dung WHERE ma=p_actor AND trang_thai='ACTIVE';
    IF p_role IS NULL OR p_role NOT IN ('ADMIN','MANAGER','SALE')
       OR (p_write AND p_role NOT IN ('ADMIN','MANAGER')) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='FORBIDDEN';
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_purchase_amounts$$
CREATE PROCEDURE sp_purchase_amounts(IN p_purchase BIGINT,OUT p_status VARCHAR(35),
    OUT p_total DECIMAL(38,2),OUT p_paid DECIMAL(38,2),OUT p_refunded DECIMAL(38,2))
BEGIN
    SELECT p.status,
        IF(p.status='CANCELLED',0.00,COALESCE(p.quote_goods_vnd,0.00)
           +COALESCE(p.quote_purchasing_fee_vnd,0.00)
           +COALESCE(o.phi_van_chuyen,p.quote_shipping_fee_vnd,0.00))
    INTO p_status,p_total
    FROM don_mua_hang p LEFT JOIN don_hang o ON o.ma=p.shipment_id WHERE p.id=p_purchase;
    SELECT COALESCE(SUM(IF(loai_giao_dich='PAYMENT',so_tien,0.00)),0.00),
           COALESCE(SUM(IF(loai_giao_dich='REFUND',so_tien,0.00)),0.00)
    INTO p_paid,p_refunded FROM thanh_toan WHERE ma_don_mua=p_purchase;
END$$

DROP PROCEDURE IF EXISTS sp_purchase_payment_summary$$
CREATE PROCEDURE sp_purchase_payment_summary(IN p_actor BIGINT,IN p_purchase BIGINT)
BEGIN
    DECLARE v_role VARCHAR(20);
    DECLARE v_status VARCHAR(35);
    DECLARE v_total DECIMAL(38,2);
    DECLARE v_paid DECIMAL(38,2);
    DECLARE v_refunded DECIMAL(38,2);
    CALL sp_money_actor(p_actor,FALSE,v_role);
    IF NOT EXISTS(SELECT 1 FROM don_mua_hang p JOIN khach_hang c ON c.ma=p.customer_id
        WHERE p.id=p_purchase AND (v_role IN ('ADMIN','MANAGER') OR c.ma_nhan_vien_phu_trach=p_actor)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='NOT_FOUND';
    END IF;
    CALL sp_purchase_amounts(p_purchase,v_status,v_total,v_paid,v_refunded);
    SELECT p.id AS purchase_id,p.code AS purchase_code,p.status,'VND' AS currency,
        p.shipment_id AS shipping_order_id,COALESCE(p.quote_goods_vnd,0.00) AS goods_vnd,
        COALESCE(p.quote_purchasing_fee_vnd,0.00) AS purchasing_fee_vnd,
        COALESCE(o.phi_van_chuyen,p.quote_shipping_fee_vnd,0.00) AS shipping_fee_vnd,
        v_total AS total_due,v_paid AS total_paid,v_refunded AS total_refunded,
        v_paid-v_refunded AS net_paid,GREATEST(v_total-v_paid+v_refunded,0.00) AS amount_due,
        GREATEST(v_paid-v_refunded-v_total,0.00) AS refund_due,
        CASE WHEN v_paid-v_refunded>v_total THEN 'REFUND_DUE'
             WHEN p.status='CANCELLED' THEN 'CANCELLED'
             WHEN v_paid-v_refunded=v_total THEN 'PAID'
             WHEN v_paid>v_refunded THEN 'PARTIAL' ELSE 'UNPAID' END AS payment_status
    FROM don_mua_hang p LEFT JOIN don_hang o ON o.ma=p.shipment_id WHERE p.id=p_purchase;
END$$

DROP PROCEDURE IF EXISTS sp_get_money_entry$$
CREATE PROCEDURE sp_get_money_entry(IN p_actor BIGINT,IN p_id BIGINT)
BEGIN
    DECLARE v_role VARCHAR(20);
    CALL sp_money_actor(p_actor,FALSE,v_role);
    SELECT t.ma AS id,t.ma_don_hang AS order_id,t.ma_don_mua AS purchase_id,
        t.so_tien AS amount,t.loai_giao_dich AS transaction_type,t.phuong_thuc AS method,
        t.ma_tham_chieu AS reference_code,t.nguoi_tao AS created_by,t.ngay_tao AS created_at
    FROM thanh_toan t LEFT JOIN don_hang o ON o.ma=t.ma_don_hang
    LEFT JOIN don_mua_hang p ON p.id=t.ma_don_mua
    JOIN khach_hang c ON c.ma=COALESCE(p.customer_id,o.ma_khach_hang)
    WHERE t.ma=p_id AND (v_role IN ('ADMIN','MANAGER') OR c.ma_nhan_vien_phu_trach=p_actor);
END$$

DROP PROCEDURE IF EXISTS sp_list_money_entries$$
CREATE PROCEDURE sp_list_money_entries(IN p_actor BIGINT,IN p_order BIGINT,IN p_purchase BIGINT,
    IN p_type VARCHAR(10),IN p_method VARCHAR(20),IN p_from DATETIME(6),IN p_to DATETIME(6),
    IN p_search VARCHAR(80),IN p_limit INT,IN p_offset INT)
BEGIN
    DECLARE v_role VARCHAR(20);
    CALL sp_money_actor(p_actor,FALSE,v_role);
    SELECT t.ma AS id,t.ma_don_hang AS order_id,t.ma_don_mua AS purchase_id,
        t.so_tien AS amount,t.loai_giao_dich AS transaction_type,t.phuong_thuc AS method,
        t.ma_tham_chieu AS reference_code,t.nguoi_tao AS created_by,t.ngay_tao AS created_at
    FROM thanh_toan t LEFT JOIN don_hang o ON o.ma=t.ma_don_hang
    LEFT JOIN don_mua_hang p ON p.id=t.ma_don_mua
    JOIN khach_hang c ON c.ma=COALESCE(p.customer_id,o.ma_khach_hang)
    WHERE (v_role IN ('ADMIN','MANAGER') OR c.ma_nhan_vien_phu_trach=p_actor)
      AND (p_order IS NULL OR t.ma_don_hang=p_order OR p.shipment_id=p_order)
      AND (p_purchase IS NULL OR t.ma_don_mua=p_purchase)
      AND (p_type IS NULL OR t.loai_giao_dich=p_type)
      AND (p_method IS NULL OR t.phuong_thuc=p_method)
      AND (p_from IS NULL OR t.ngay_tao>=p_from) AND (p_to IS NULL OR t.ngay_tao<=p_to)
      AND (p_search IS NULL OR LOCATE(p_search,t.ma_tham_chieu)>0)
    ORDER BY t.ngay_tao DESC,t.ma DESC LIMIT p_limit OFFSET p_offset;
END$$

DROP PROCEDURE IF EXISTS sp_shipment_payment_summary$$
CREATE PROCEDURE sp_shipment_payment_summary(IN p_actor BIGINT,IN p_order BIGINT)
BEGIN
    DECLARE v_role VARCHAR(20);
    DECLARE v_purchase BIGINT;
    CALL sp_money_actor(p_actor,FALSE,v_role);
    SELECT id INTO v_purchase FROM don_mua_hang WHERE shipment_id=p_order;
    IF v_purchase IS NOT NULL THEN
        CALL sp_purchase_payment_summary(p_actor,v_purchase);
    ELSE
        SELECT o.ma AS order_id,o.ma_don AS order_code,o.trang_thai AS order_status,'VND' AS currency,
            o.phi_van_chuyen AS shipping_fee,COALESCE(t.paid,0.00) AS total_paid,
            COALESCE(t.refunded,0.00) AS total_refunded,COALESCE(t.paid,0.00)-COALESCE(t.refunded,0.00) AS net_paid,
            GREATEST(IF(o.trang_thai='CANCELLED',0.00,o.phi_van_chuyen)-COALESCE(t.paid,0.00)+COALESCE(t.refunded,0.00),0.00) AS amount_due,
            GREATEST(COALESCE(t.paid,0.00)-COALESCE(t.refunded,0.00)-IF(o.trang_thai='CANCELLED',0.00,o.phi_van_chuyen),0.00) AS refund_due,
            CASE WHEN COALESCE(t.paid,0.00)-COALESCE(t.refunded,0.00)>IF(o.trang_thai='CANCELLED',0.00,o.phi_van_chuyen) THEN 'REFUND_DUE'
                 WHEN o.trang_thai='CANCELLED' THEN 'CANCELLED'
                 WHEN COALESCE(t.paid,0.00)-COALESCE(t.refunded,0.00)=o.phi_van_chuyen THEN 'PAID'
                 WHEN COALESCE(t.paid,0.00)>COALESCE(t.refunded,0.00) THEN 'PARTIAL' ELSE 'UNPAID' END AS payment_status
        FROM don_hang o JOIN khach_hang c ON c.ma=o.ma_khach_hang
        LEFT JOIN (SELECT ma_don_hang,SUM(IF(loai_giao_dich='PAYMENT',so_tien,0.00)) AS paid,
             SUM(IF(loai_giao_dich='REFUND',so_tien,0.00)) AS refunded
             FROM thanh_toan GROUP BY ma_don_hang) t ON t.ma_don_hang=o.ma
        WHERE o.ma=p_order AND (v_role IN ('ADMIN','MANAGER') OR c.ma_nhan_vien_phu_trach=p_actor);
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_record_money$$
CREATE PROCEDURE sp_record_money(IN p_actor BIGINT,IN p_order BIGINT,IN p_purchase BIGINT,
    IN p_amount DECIMAL(18,2),IN p_type VARCHAR(10),IN p_method VARCHAR(20),IN p_reference VARCHAR(80))
BEGIN
    DECLARE v_role VARCHAR(20);
    DECLARE v_order BIGINT DEFAULT p_order;
    DECLARE v_purchase BIGINT DEFAULT p_purchase;
    DECLARE v_customer BIGINT;
    DECLARE v_locked BIGINT;
    DECLARE v_status VARCHAR(35);
    DECLARE v_total DECIMAL(38,2);
    DECLARE v_paid DECIMAL(38,2);
    DECLARE v_refunded DECIMAL(38,2);
    DECLARE v_id BIGINT;
    DECLARE v_old_order BIGINT;
    DECLARE v_old_purchase BIGINT;
    DECLARE v_old_amount DECIMAL(18,2);
    DECLARE v_old_type VARCHAR(10);
    DECLARE v_old_method VARCHAR(20);
    DECLARE v_replayed BOOLEAN DEFAULT FALSE;
    CALL sp_money_actor(p_actor,TRUE,v_role);
    IF (p_order IS NULL)=(p_purchase IS NULL) OR p_amount IS NULL OR p_amount<=0
       OR p_type IS NULL OR p_type NOT IN ('PAYMENT','REFUND')
       OR p_method IS NULL OR p_method NOT IN ('CASH','BANK_TRANSFER')
       OR p_reference IS NULL OR CHAR_LENGTH(TRIM(p_reference))<3 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_PAYMENT';
    END IF;
    IF p_order IS NOT NULL THEN
        SELECT id INTO v_purchase FROM don_mua_hang WHERE shipment_id=p_order;
        IF v_purchase IS NOT NULL THEN SET v_order=NULL; END IF;
    END IF;
    IF v_purchase IS NOT NULL THEN
        SELECT customer_id INTO v_customer FROM don_mua_hang WHERE id=v_purchase;
    ELSE
        SELECT ma_khach_hang INTO v_customer FROM don_hang WHERE ma=v_order;
    END IF;
    IF v_customer IS NULL THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='NOT_FOUND'; END IF;
    SELECT ma INTO v_locked FROM khach_hang WHERE ma=v_customer FOR UPDATE;
    IF p_order IS NOT NULL THEN
        SET v_purchase=NULL;
        SELECT id INTO v_purchase FROM don_mua_hang WHERE shipment_id=p_order;
        SET v_order=IF(v_purchase IS NULL,p_order,NULL);
    END IF;
    IF v_purchase IS NOT NULL THEN
        SELECT id INTO v_locked FROM don_mua_hang WHERE id=v_purchase FOR UPDATE;
        CALL sp_purchase_amounts(v_purchase,v_status,v_total,v_paid,v_refunded);
    ELSE
        SELECT trang_thai,IF(trang_thai='CANCELLED',0.00,phi_van_chuyen)
        INTO v_status,v_total FROM don_hang WHERE ma=v_order FOR UPDATE;
        SELECT COALESCE(SUM(IF(loai_giao_dich='PAYMENT',so_tien,0.00)),0.00),
               COALESCE(SUM(IF(loai_giao_dich='REFUND',so_tien,0.00)),0.00)
        INTO v_paid,v_refunded FROM thanh_toan WHERE ma_don_hang=v_order;
    END IF;
    SELECT ma,ma_don_hang,ma_don_mua,so_tien,loai_giao_dich,phuong_thuc
    INTO v_id,v_old_order,v_old_purchase,v_old_amount,v_old_type,v_old_method
    FROM thanh_toan WHERE ma_tham_chieu=p_reference;
    IF v_id IS NOT NULL THEN
        IF NOT(v_old_order<=>v_order) OR NOT(v_old_purchase<=>v_purchase)
           OR v_old_amount<>p_amount OR v_old_type<>p_type OR v_old_method<>p_method THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='REFERENCE_CONFLICT';
        END IF;
        SET v_replayed=TRUE;
    ELSE
        IF v_paid<v_refunded THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='LEDGER_INCONSISTENT'; END IF;
        IF p_type='PAYMENT' THEN
            IF v_status NOT IN ('SUBMITTED','PURCHASED','COMPLETED','CONFIRMED','SHIPPING','DELIVERED') THEN
                SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_NOT_PAYABLE';
            END IF;
            IF p_amount>v_total-v_paid+v_refunded THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='OVERPAYMENT'; END IF;
        ELSEIF p_amount>v_paid-v_refunded THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='OVER_REFUND';
        END IF;
        INSERT INTO thanh_toan(ma_don_hang,ma_don_mua,so_tien,loai_giao_dich,phuong_thuc,ma_tham_chieu,nguoi_tao)
        VALUES(v_order,v_purchase,p_amount,p_type,p_method,p_reference,p_actor);
        SET v_id=LAST_INSERT_ID();
    END IF;
    SELECT ma AS id,ma_don_hang AS order_id,ma_don_mua AS purchase_id,so_tien AS amount,
        loai_giao_dich AS transaction_type,phuong_thuc AS method,ma_tham_chieu AS reference_code,
        nguoi_tao AS created_by,ngay_tao AS created_at,v_replayed AS replayed
    FROM thanh_toan WHERE ma=v_id;
END$$

DROP PROCEDURE IF EXISTS sp_record_shipment_payment$$
CREATE PROCEDURE sp_record_shipment_payment(IN p_actor BIGINT,IN p_order BIGINT,IN p_amount DECIMAL(18,2),
    IN p_type VARCHAR(10),IN p_method VARCHAR(20),IN p_reference VARCHAR(80))
BEGIN
    CALL sp_record_money(p_actor,p_order,NULL,p_amount,p_type,p_method,p_reference);
END$$

DROP PROCEDURE IF EXISTS sp_record_purchase_payment$$
CREATE PROCEDURE sp_record_purchase_payment(IN p_actor BIGINT,IN p_purchase BIGINT,IN p_amount DECIMAL(18,2),
    IN p_type VARCHAR(10),IN p_method VARCHAR(20),IN p_reference VARCHAR(80))
BEGIN
    CALL sp_record_money(p_actor,NULL,p_purchase,p_amount,p_type,p_method,p_reference);
END$$
DELIMITER ;
