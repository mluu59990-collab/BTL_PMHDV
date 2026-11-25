-- Toàn bộ truy vấn sổ công nợ và chứng từ qua stored procedure.
-- Không COMMIT/ROLLBACK trong thủ tục: transaction do request/CLI sở hữu.
-- Có thể chạy lại để nâng cấp DB hiện có, không xóa bảng hoặc dữ liệu.
USE cms_logistics;
DELIMITER $$

-- sp_fin_get_customer_policy: policy
DROP PROCEDURE IF EXISTS sp_fin_get_customer_policy$$
CREATE PROCEDURE sp_fin_get_customer_policy(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM chinh_sach_cong_no
    WHERE customer_id=p_id;
END$$

-- sp_fin_set_customer_policy: set_policy
DROP PROCEDURE IF EXISTS sp_fin_set_customer_policy$$
CREATE PROCEDURE sp_fin_set_customer_policy(
    IN p_id BIGINT,
    IN p_actor BIGINT,
    IN p_require_settlement_on_completion BOOLEAN,
    IN p_require_payment_before_delivery BOOLEAN,
    IN p_purchase_payment_pct DECIMAL(7,4),
    IN p_maker_checker_threshold DECIMAL(18,2)
)
BEGIN
    INSERT INTO chinh_sach_cong_no(customer_id,actor_id,require_settlement_on_completion,
        require_payment_before_delivery,purchase_payment_pct,maker_checker_threshold) VALUES(p_id,p_actor,
        p_require_settlement_on_completion,p_require_payment_before_delivery,p_purchase_payment_pct,
        p_maker_checker_threshold)
    ON DUPLICATE KEY UPDATE actor_id=p_actor,
        require_settlement_on_completion=p_require_settlement_on_completion,
        require_payment_before_delivery=p_require_payment_before_delivery,
        purchase_payment_pct=p_purchase_payment_pct,maker_checker_threshold=p_maker_checker_threshold,
        updated_at=UTC_TIMESTAMP(6);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_upsert_reconciliation_exception: exception
DROP PROCEDURE IF EXISTS sp_fin_upsert_reconciliation_exception$$
CREATE PROCEDURE sp_fin_upsert_reconciliation_exception(
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_customer BIGINT,
    IN p_order BIGINT,
    IN p_kind LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_detail LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_owner BIGINT
)
BEGIN
    INSERT INTO ngoai_le_doi_soat(source_key,customer_id,order_id,kind,detail,owner_id) VALUES(p_key,
        p_customer,p_order,p_kind,p_detail,p_owner)
    ON DUPLICATE KEY UPDATE status='OPEN',detail=p_detail,owner_id=COALESCE(owner_id,p_owner),
        updated_at=UTC_TIMESTAMP(6);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_first_active_manager: exception
DROP PROCEDURE IF EXISTS sp_fin_first_active_manager$$
CREATE PROCEDURE sp_fin_first_active_manager()
BEGIN
    SELECT MIN(ma)
    FROM nguoi_dung
    WHERE vai_tro IN ('ADMIN','MANAGER') AND trang_thai='ACTIVE';
END$$

-- sp_fin_get_charge_by_source: post_charge
DROP PROCEDURE IF EXISTS sp_fin_get_charge_by_source$$
CREATE PROCEDURE sp_fin_get_charge_by_source(
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    SELECT *
    FROM khoan_phai_thu
    WHERE source_key=p_key;
END$$

-- sp_fin_post_source_charge: post_charge
DROP PROCEDURE IF EXISTS sp_fin_post_source_charge$$
CREATE PROCEDURE sp_fin_post_source_charge(
    IN p_order BIGINT,
    IN p_kind LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_amount DECIMAL(18,2),
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_source LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_source_id BIGINT,
    IN p_version LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_nature LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_reason LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT
)
BEGIN
    INSERT INTO khoan_phai_thu(order_id,charge_type,amount,source_key,source_type,source_id,source_version,
        collection_nature,reason,actor_id,approved_by) VALUES(p_order,p_kind,p_amount,p_key,p_source,
        p_source_id,p_version,p_nature,p_reason,p_actor,p_actor);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_primary_purchase_shipment: sync_order
DROP PROCEDURE IF EXISTS sp_fin_primary_purchase_shipment$$
CREATE PROCEDURE sp_fin_primary_purchase_shipment(
    IN p_id BIGINT
)
BEGIN
    SELECT shipment_id
    FROM don_mua_hang
    WHERE id=p_id;
END$$

-- sp_fin_purchase_freight_sources: sync_order
DROP PROCEDURE IF EXISTS sp_fin_purchase_freight_sources$$
CREATE PROCEDURE sp_fin_purchase_freight_sources(
    IN p_id BIGINT
)
BEGIN
    SELECT s.shipment_id,o.phi_van_chuyen AS fee
    FROM lien_ket_van_chuyen s
    JOIN don_hang o ON o.ma=s.shipment_id
    WHERE s.purchase_id=p_id
    ORDER BY s.shipment_id;
END$$

-- sp_fin_total_posted_freight: sync_order
DROP PROCEDURE IF EXISTS sp_fin_total_posted_freight$$
CREATE PROCEDURE sp_fin_total_posted_freight(
    IN p_id BIGINT
)
BEGIN
    SELECT COALESCE(SUM(amount),0)
    FROM khoan_phai_thu
    WHERE order_id=p_id AND charge_type='FREIGHT' AND status='POSTED';
END$$

-- sp_fin_next_freight_version: sync_order
DROP PROCEDURE IF EXISTS sp_fin_next_freight_version$$
CREATE PROCEDURE sp_fin_next_freight_version(
    IN p_id BIGINT
)
BEGIN
    SELECT COUNT(*)+1
    FROM khoan_phai_thu
    WHERE order_id=p_id AND source_type='SHIPMENT';
END$$

-- sp_fin_mark_source_as_freight: sync_order
DROP PROCEDURE IF EXISTS sp_fin_mark_source_as_freight$$
CREATE PROCEDURE sp_fin_mark_source_as_freight(
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    UPDATE khoan_phai_thu SET charge_type='FREIGHT'
    WHERE source_key=p_key;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_total_posted_charges: sync_order
DROP PROCEDURE IF EXISTS sp_fin_total_posted_charges$$
CREATE PROCEDURE sp_fin_total_posted_charges(
    IN p_id BIGINT
)
BEGIN
    SELECT COALESCE(SUM(amount),0)
    FROM khoan_phai_thu
    WHERE order_id=p_id AND status='POSTED';
END$$

-- sp_fin_lock_shipment_link: link_existing
DROP PROCEDURE IF EXISTS sp_fin_lock_shipment_link$$
CREATE PROCEDURE sp_fin_lock_shipment_link(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM lien_ket_van_chuyen
    WHERE shipment_id=p_id FOR UPDATE;
END$$

-- sp_fin_link_purchase_shipment: link_existing
DROP PROCEDURE IF EXISTS sp_fin_link_purchase_shipment$$
CREATE PROCEDURE sp_fin_link_purchase_shipment(
    IN p_ship BIGINT,
    IN p_order BIGINT
)
BEGIN
    INSERT INTO lien_ket_van_chuyen(shipment_id,purchase_id) VALUES(p_ship,p_order);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_legacy_customer_payments: sync_legacy
DROP PROCEDURE IF EXISTS sp_fin_legacy_customer_payments$$
CREATE PROCEDURE sp_fin_legacy_customer_payments(
    IN p_customer BIGINT
)
BEGIN
    SELECT t.*,s.purchase_id
    FROM thanh_toan t
    JOIN don_hang d ON d.ma=t.ma_don_hang
    LEFT JOIN lien_ket_van_chuyen s ON s.shipment_id=t.ma_don_hang
    WHERE d.ma_khach_hang=p_customer
    ORDER BY t.ma;
END$$

-- sp_fin_get_transaction_by_legacy: sync_legacy
DROP PROCEDURE IF EXISTS sp_fin_get_transaction_by_legacy$$
CREATE PROCEDURE sp_fin_get_transaction_by_legacy(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM giao_dich_tien
    WHERE legacy_id=p_id;
END$$

-- sp_fin_create_legacy_transaction: sync_legacy
DROP PROCEDURE IF EXISTS sp_fin_create_legacy_transaction$$
CREATE PROCEDURE sp_fin_create_legacy_transaction(
    IN p_customer BIGINT,
    IN p_kind LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_amount DECIMAL(18,2),
    IN p_method LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_reference LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_legacy BIGINT,
    IN p_hash LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT,
    IN p_time DATETIME(6)
)
BEGIN
    INSERT INTO giao_dich_tien(customer_id,transaction_type,amount,status,method,reference_code,
        idempotency_key,legacy_id,payload_hash,actor_id,confirmed_by,reason,occurred_at,confirmed_at)
        VALUES(p_customer,p_kind,p_amount,'CONFIRMED',p_method,p_reference,p_key,p_legacy,p_hash,p_actor,
        p_actor,'Kế thừa thu/hoàn vận chuyển',p_time,p_time);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_upsert_legacy_allocation: sync_legacy
DROP PROCEDURE IF EXISTS sp_fin_upsert_legacy_allocation$$
CREATE PROCEDURE sp_fin_upsert_legacy_allocation(
    IN p_payment BIGINT,
    IN p_order BIGINT,
    IN p_amount DECIMAL(18,2),
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT
)
BEGIN
    INSERT INTO phan_bo_thanh_toan(payment_id,order_id,amount,request_key,actor_id) VALUES(p_payment,p_order,
        p_amount,p_key,p_actor)
    ON DUPLICATE KEY UPDATE request_key=request_key;
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_resolve_legacy_exception: sync_legacy
DROP PROCEDURE IF EXISTS sp_fin_resolve_legacy_exception$$
CREATE PROCEDURE sp_fin_resolve_legacy_exception(
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    UPDATE ngoai_le_doi_soat SET status='RESOLVED',updated_at=UTC_TIMESTAMP(6)
    WHERE source_key=p_key;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_allocated_payment_totals: balance
DROP PROCEDURE IF EXISTS sp_fin_allocated_payment_totals$$
CREATE PROCEDURE sp_fin_allocated_payment_totals(
    IN p_id BIGINT
)
BEGIN
    SELECT COALESCE(SUM(IF(t.transaction_type='RECEIPT',a.amount,0)),0) AS receipts,
        COALESCE(SUM(IF(t.transaction_type='REFUND',a.amount,0)),0) AS refunds,MAX(t.confirmed_at) AS
        last_payment_at
    FROM phan_bo_thanh_toan a
    JOIN giao_dich_tien t ON t.id=a.payment_id
    WHERE a.order_id=p_id AND t.status='CONFIRMED';
END$$

-- sp_fin_pending_order_financial_actions: pending
DROP PROCEDURE IF EXISTS sp_fin_pending_order_financial_actions$$
CREATE PROCEDURE sp_fin_pending_order_financial_actions(
    IN p_id BIGINT
)
BEGIN
    SELECT (SELECT COUNT(*)
    FROM giao_dich_tien t
    JOIN don_mua_hang h ON h.customer_id=t.customer_id
    WHERE h.id=p_id AND t.transaction_type='REFUND' AND t.status='PENDING') + (SELECT COUNT(*)
    FROM khoan_phai_thu
    WHERE order_id=p_id AND status='PENDING');
END$$

-- sp_fin_customer_purchase_ids: customer_outstanding
DROP PROCEDURE IF EXISTS sp_fin_customer_purchase_ids$$
CREATE PROCEDURE sp_fin_customer_purchase_ids(
    IN p_customer BIGINT
)
BEGIN
    SELECT id
    FROM don_mua_hang
    WHERE customer_id=p_customer;
END$$

-- sp_fin_valid_credit_approvals: valid_credit
DROP PROCEDURE IF EXISTS sp_fin_valid_credit_approvals$$
CREATE PROCEDURE sp_fin_valid_credit_approvals(
    IN p_customer BIGINT,
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM duyet_cong_no
    WHERE customer_id=p_customer AND status='APPROVED' AND due_at>UTC_TIMESTAMP(6) AND (order_id IS NULL OR
        order_id=p_id)
    ORDER BY due_at,id;
END$$

-- sp_fin_expired_credit_count: summary
DROP PROCEDURE IF EXISTS sp_fin_expired_credit_count$$
CREATE PROCEDURE sp_fin_expired_credit_count(
    IN p_customer BIGINT,
    IN p_id BIGINT
)
BEGIN
    SELECT COUNT(*)
    FROM duyet_cong_no
    WHERE customer_id=p_customer AND status='APPROVED' AND due_at<=UTC_TIMESTAMP(6) AND (order_id=p_id OR
        order_id IS NULL);
END$$

-- sp_fin_earliest_credit_due: summary
DROP PROCEDURE IF EXISTS sp_fin_earliest_credit_due$$
CREATE PROCEDURE sp_fin_earliest_credit_due(
    IN p_customer BIGINT,
    IN p_id BIGINT
)
BEGIN
    SELECT MIN(due_at)
    FROM duyet_cong_no
    WHERE customer_id=p_customer AND status='APPROVED' AND (order_id=p_id OR order_id IS NULL);
END$$

-- sp_fin_order_invoice_allocations: summary
DROP PROCEDURE IF EXISTS sp_fin_order_invoice_allocations$$
CREATE PROCEDURE sp_fin_order_invoice_allocations(
    IN p_id BIGINT
)
BEGIN
    SELECT a.*,h.code,h.status AS invoice_status
    FROM phan_bo_hoa_don a
    JOIN hoa_don h ON h.id=a.invoice_id
    WHERE a.order_id=p_id AND a.status='ACTIVE';
END$$

-- sp_fin_get_transaction_by_key: create_transaction
DROP PROCEDURE IF EXISTS sp_fin_get_transaction_by_key$$
CREATE PROCEDURE sp_fin_get_transaction_by_key(
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    SELECT *
    FROM giao_dich_tien
    WHERE idempotency_key=p_key;
END$$

-- sp_fin_get_transaction: create_transaction
DROP PROCEDURE IF EXISTS sp_fin_get_transaction$$
CREATE PROCEDURE sp_fin_get_transaction(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM giao_dich_tien
    WHERE id=p_id;
END$$

-- sp_fin_create_transaction: create_transaction
DROP PROCEDURE IF EXISTS sp_fin_create_transaction$$
CREATE PROCEDURE sp_fin_create_transaction(
    IN p_customer BIGINT,
    IN p_kind LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_amount DECIMAL(18,2),
    IN p_method LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_reference LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_original BIGINT,
    IN p_hash LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT,
    IN p_reason LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_time DATETIME(6)
)
BEGIN
    INSERT INTO giao_dich_tien(customer_id,transaction_type,amount,method,reference_code,idempotency_key,
        original_receipt_id,payload_hash,actor_id,reason,occurred_at) VALUES(p_customer,p_kind,p_amount,
        p_method,p_reference,p_key,p_original,p_hash,p_actor,p_reason,p_time);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_lock_transaction: transaction
DROP PROCEDURE IF EXISTS sp_fin_lock_transaction$$
CREATE PROCEDURE sp_fin_lock_transaction(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM giao_dich_tien
    WHERE id=p_id FOR UPDATE;
END$$

-- sp_fin_customer_net_cash: confirm
DROP PROCEDURE IF EXISTS sp_fin_customer_net_cash$$
CREATE PROCEDURE sp_fin_customer_net_cash(
    IN p_id BIGINT
)
BEGIN
    SELECT COALESCE(SUM(IF(transaction_type='RECEIPT',amount,-amount)),0)
    FROM giao_dich_tien
    WHERE customer_id=p_id AND status='CONFIRMED';
END$$

-- sp_fin_original_receipt_refunded: confirm
DROP PROCEDURE IF EXISTS sp_fin_original_receipt_refunded$$
CREATE PROCEDURE sp_fin_original_receipt_refunded(
    IN p_id BIGINT
)
BEGIN
    SELECT COALESCE(SUM(amount),0)
    FROM giao_dich_tien
    WHERE original_receipt_id=p_id AND status='CONFIRMED';
END$$

-- sp_fin_confirm_transaction: confirm
DROP PROCEDURE IF EXISTS sp_fin_confirm_transaction$$
CREATE PROCEDURE sp_fin_confirm_transaction(
    IN p_actor BIGINT,
    IN p_id BIGINT
)
BEGIN
    UPDATE giao_dich_tien SET status='CONFIRMED',confirmed_at=UTC_TIMESTAMP(6),confirmed_by=p_actor
    WHERE id=p_id;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_allocation_batch: allocate
DROP PROCEDURE IF EXISTS sp_fin_allocation_batch$$
CREATE PROCEDURE sp_fin_allocation_batch(
    IN p_id BIGINT,
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    SELECT order_id,amount
    FROM phan_bo_thanh_toan
    WHERE payment_id=p_id AND request_key=p_key;
END$$

-- sp_fin_allocated_transaction_amount: allocate
DROP PROCEDURE IF EXISTS sp_fin_allocated_transaction_amount$$
CREATE PROCEDURE sp_fin_allocated_transaction_amount(
    IN p_id BIGINT
)
BEGIN
    SELECT COALESCE(SUM(amount),0)
    FROM phan_bo_thanh_toan
    WHERE payment_id=p_id;
END$$

-- sp_fin_create_payment_allocation: allocate
DROP PROCEDURE IF EXISTS sp_fin_create_payment_allocation$$
CREATE PROCEDURE sp_fin_create_payment_allocation(
    IN p_payment BIGINT,
    IN p_order BIGINT,
    IN p_amount DECIMAL(18,2),
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT
)
BEGIN
    INSERT INTO phan_bo_thanh_toan(payment_id,order_id,amount,request_key,actor_id) VALUES(p_payment,p_order,
        p_amount,p_key,p_actor);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_payment_allocations: allocate
DROP PROCEDURE IF EXISTS sp_fin_payment_allocations$$
CREATE PROCEDURE sp_fin_payment_allocations(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM phan_bo_thanh_toan
    WHERE payment_id=p_id;
END$$

-- sp_fin_confirmed_refund_count: change_transaction
DROP PROCEDURE IF EXISTS sp_fin_confirmed_refund_count$$
CREATE PROCEDURE sp_fin_confirmed_refund_count(
    IN p_id BIGINT
)
BEGIN
    SELECT COUNT(*)
    FROM giao_dich_tien
    WHERE original_receipt_id=p_id AND status='CONFIRMED';
END$$

-- sp_fin_grouped_payment_allocations: change_transaction
DROP PROCEDURE IF EXISTS sp_fin_grouped_payment_allocations$$
CREATE PROCEDURE sp_fin_grouped_payment_allocations(
    IN p_id BIGINT
)
BEGIN
    SELECT order_id,SUM(amount) AS amount
    FROM phan_bo_thanh_toan
    WHERE payment_id=p_id
    GROUP BY order_id;
END$$

-- sp_fin_change_transaction_status: change_transaction
DROP PROCEDURE IF EXISTS sp_fin_change_transaction_status$$
CREATE PROCEDURE sp_fin_change_transaction_status(
    IN p_status LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT
)
BEGIN
    UPDATE giao_dich_tien SET status=p_status,reversed_at=UTC_TIMESTAMP(6)
    WHERE id=p_id;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_create_manual_charge: adjustment
DROP PROCEDURE IF EXISTS sp_fin_create_manual_charge$$
CREATE PROCEDURE sp_fin_create_manual_charge(
    IN p_order BIGINT,
    IN p_kind LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_amount DECIMAL(18,2),
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_nature LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_reason LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_status LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT
)
BEGIN
    INSERT INTO khoan_phai_thu(order_id,charge_type,amount,source_key,source_type,source_id,source_version,
        collection_nature,reason,status,actor_id) VALUES(p_order,p_kind,p_amount,p_key,'MANUAL',p_order,'1',
        p_nature,p_reason,p_status,p_actor);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_get_charge: adjustment
DROP PROCEDURE IF EXISTS sp_fin_get_charge$$
CREATE PROCEDURE sp_fin_get_charge(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM khoan_phai_thu
    WHERE id=p_id;
END$$

-- sp_fin_get_order_charge: approve_adjustment
DROP PROCEDURE IF EXISTS sp_fin_get_order_charge$$
CREATE PROCEDURE sp_fin_get_order_charge(
    IN p_id BIGINT,
    IN p_order BIGINT
)
BEGIN
    SELECT *
    FROM khoan_phai_thu
    WHERE id=p_id AND order_id=p_order;
END$$

-- sp_fin_approve_charge: approve_adjustment
DROP PROCEDURE IF EXISTS sp_fin_approve_charge$$
CREATE PROCEDURE sp_fin_approve_charge(
    IN p_actor BIGINT,
    IN p_id BIGINT
)
BEGIN
    UPDATE khoan_phai_thu SET status='POSTED',approved_by=p_actor
    WHERE id=p_id;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_get_credit_by_key: request_credit
DROP PROCEDURE IF EXISTS sp_fin_get_credit_by_key$$
CREATE PROCEDURE sp_fin_get_credit_by_key(
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    SELECT *
    FROM duyet_cong_no
    WHERE request_key=p_key;
END$$

-- sp_fin_create_credit_approval: request_credit
DROP PROCEDURE IF EXISTS sp_fin_create_credit_approval$$
CREATE PROCEDURE sp_fin_create_credit_approval(
    IN p_customer BIGINT,
    IN p_order BIGINT,
    IN p_entity LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_limit DECIMAL(18,2),
    IN p_due DATETIME(6),
    IN p_reason LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_hash LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT
)
BEGIN
    INSERT INTO duyet_cong_no(customer_id,order_id,order_entity,approved_limit,due_at,reason,request_key,
        payload_hash,actor_id) VALUES(p_customer,p_order,p_entity,p_limit,p_due,p_reason,p_key,p_hash,
        p_actor);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_get_credit_approval: request_credit
DROP PROCEDURE IF EXISTS sp_fin_get_credit_approval$$
CREATE PROCEDURE sp_fin_get_credit_approval(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM duyet_cong_no
    WHERE id=p_id;
END$$

-- sp_fin_change_credit_status: credit_action
DROP PROCEDURE IF EXISTS sp_fin_change_credit_status$$
CREATE PROCEDURE sp_fin_change_credit_status(
    IN p_status LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT,
    IN p_id BIGINT
)
BEGIN
    UPDATE duyet_cong_no SET status=p_status,approver_id=p_actor,approved_at=UTC_TIMESTAMP(6)
    WHERE id=p_id;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_invoice_allocation_batch: invoice_allocations
DROP PROCEDURE IF EXISTS sp_fin_invoice_allocation_batch$$
CREATE PROCEDURE sp_fin_invoice_allocation_batch(
    IN p_id BIGINT,
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    SELECT *
    FROM phan_bo_hoa_don
    WHERE invoice_id=p_id AND request_key=p_key;
END$$

-- sp_fin_invoice_allocated_amount: invoice_allocations
DROP PROCEDURE IF EXISTS sp_fin_invoice_allocated_amount$$
CREATE PROCEDURE sp_fin_invoice_allocated_amount(
    IN p_id BIGINT
)
BEGIN
    SELECT COALESCE(SUM(amount),0)
    FROM phan_bo_hoa_don
    WHERE invoice_id=p_id AND status='ACTIVE';
END$$

-- sp_fin_create_invoice_allocation: invoice_allocations
DROP PROCEDURE IF EXISTS sp_fin_create_invoice_allocation$$
CREATE PROCEDURE sp_fin_create_invoice_allocation(
    IN p_invoice BIGINT,
    IN p_order BIGINT,
    IN p_amount DECIMAL(18,2),
    IN p_nature LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT
)
BEGIN
    INSERT INTO phan_bo_hoa_don(invoice_id,order_id,amount,collection_nature,request_key,actor_id)
        VALUES(p_invoice,p_order,p_amount,p_nature,p_key,p_actor);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

-- sp_fin_invoice_allocations: invoice_allocations
DROP PROCEDURE IF EXISTS sp_fin_invoice_allocations$$
CREATE PROCEDURE sp_fin_invoice_allocations(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM phan_bo_hoa_don
    WHERE invoice_id=p_id
    ORDER BY id;
END$$

-- sp_fin_customer_purchase_ids_ordered: customer_report
DROP PROCEDURE IF EXISTS sp_fin_customer_purchase_ids_ordered$$
CREATE PROCEDURE sp_fin_customer_purchase_ids_ordered(
    IN p_id BIGINT
)
BEGIN
    SELECT id
    FROM don_mua_hang
    WHERE customer_id=p_id
    ORDER BY id;
END$$

-- sp_fin_customer_net_cash_report: customer_report
DROP PROCEDURE IF EXISTS sp_fin_customer_net_cash_report$$
CREATE PROCEDURE sp_fin_customer_net_cash_report(
    IN p_id BIGINT
)
BEGIN
    SELECT COALESCE(SUM(IF(transaction_type='RECEIPT',amount,-amount)),0) AS net
    FROM giao_dich_tien
    WHERE customer_id=p_id AND status='CONFIRMED';
END$$

-- sp_fin_customer_credit_approvals: customer_report
DROP PROCEDURE IF EXISTS sp_fin_customer_credit_approvals$$
CREATE PROCEDURE sp_fin_customer_credit_approvals(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM duyet_cong_no
    WHERE customer_id=p_id
    ORDER BY id DESC;
END$$

-- sp_fin_reconciliation_customers: reconcile
DROP PROCEDURE IF EXISTS sp_fin_reconciliation_customers$$
CREATE PROCEDURE sp_fin_reconciliation_customers(
    IN p_customer BIGINT
)
BEGIN
    SELECT ma AS id
    FROM khach_hang
    WHERE (p_customer IS NULL OR ma=p_customer)
    ORDER BY ma;
END$$

-- sp_fin_resolve_exception: reconcile
DROP PROCEDURE IF EXISTS sp_fin_resolve_exception$$
CREATE PROCEDURE sp_fin_resolve_exception(
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    UPDATE ngoai_le_doi_soat SET status='RESOLVED'
    WHERE source_key=p_key;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_resolve_legacy_mismatches: reconcile
DROP PROCEDURE IF EXISTS sp_fin_resolve_legacy_mismatches$$
CREATE PROCEDURE sp_fin_resolve_legacy_mismatches(
    IN p_customer BIGINT
)
BEGIN
    UPDATE ngoai_le_doi_soat SET status='RESOLVED'
    WHERE kind='LEGACY_MISMATCH' AND (p_customer IS NULL OR customer_id=p_customer);
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_legacy_mismatches: reconcile
DROP PROCEDURE IF EXISTS sp_fin_legacy_mismatches$$
CREATE PROCEDURE sp_fin_legacy_mismatches(
    IN p_customer BIGINT
)
BEGIN
    SELECT t.ma AS id,d.ma_khach_hang AS customer_id,l.purchase_id
    FROM thanh_toan t
    JOIN don_hang d ON d.ma=t.ma_don_hang
    LEFT JOIN giao_dich_tien g ON g.legacy_id=t.ma
    LEFT JOIN lien_ket_van_chuyen l ON l.shipment_id=t.ma_don_hang
    WHERE (p_customer IS NULL OR d.ma_khach_hang=p_customer) AND (g.id IS NULL OR g.amount<>t.so_tien OR
        g.status<>'CONFIRMED' OR (l.purchase_id IS NOT NULL AND NOT EXISTS(SELECT 1
    FROM phan_bo_thanh_toan a
    WHERE a.payment_id=g.id AND a.order_id=l.purchase_id AND a.amount=t.so_tien)));
END$$

-- sp_fin_open_reconciliation_exceptions: reconcile
DROP PROCEDURE IF EXISTS sp_fin_open_reconciliation_exceptions$$
CREATE PROCEDURE sp_fin_open_reconciliation_exceptions(
    IN p_customer BIGINT
)
BEGIN
    SELECT *
    FROM ngoai_le_doi_soat
    WHERE status='OPEN' AND (p_customer IS NULL OR customer_id=p_customer)
    ORDER BY source_key;
END$$

-- sp_fin_pending_transaction_count: reconcile
DROP PROCEDURE IF EXISTS sp_fin_pending_transaction_count$$
CREATE PROCEDURE sp_fin_pending_transaction_count()
BEGIN
    SELECT COUNT(*)
    FROM giao_dich_tien
    WHERE status='PENDING';
END$$

-- sp_fin_unallocated_receipt_count: reconcile
DROP PROCEDURE IF EXISTS sp_fin_unallocated_receipt_count$$
CREATE PROCEDURE sp_fin_unallocated_receipt_count()
BEGIN
    SELECT COUNT(*)
    FROM giao_dich_tien t
    WHERE t.status='CONFIRMED' AND t.transaction_type='RECEIPT' AND t.amount>(SELECT COALESCE(SUM(a.amount),0)
    FROM phan_bo_thanh_toan a
    WHERE a.payment_id=t.id);
END$$

-- sp_fin_purchases_for_shipment: sync_shipping
DROP PROCEDURE IF EXISTS sp_fin_purchases_for_shipment$$
CREATE PROCEDURE sp_fin_purchases_for_shipment(
    IN p_id BIGINT
)
BEGIN
    SELECT h.id
    FROM don_mua_hang h
    WHERE (h.shipment_id=p_id OR EXISTS(SELECT 1
    FROM lien_ket_van_chuyen l
    WHERE l.purchase_id=h.id AND l.shipment_id=p_id));
END$$

-- sp_fin_purchase_ids_for_shipment: guard_shipping
DROP PROCEDURE IF EXISTS sp_fin_purchase_ids_for_shipment$$
CREATE PROCEDURE sp_fin_purchase_ids_for_shipment(
    IN p_id BIGINT
)
BEGIN
    SELECT purchase_id
    FROM lien_ket_van_chuyen
    WHERE shipment_id=p_id;
END$$

-- sp_fin_package_shipment: guard_package
DROP PROCEDURE IF EXISTS sp_fin_package_shipment$$
CREATE PROCEDURE sp_fin_package_shipment(
    IN p_id BIGINT
)
BEGIN
    SELECT ma_don_hang AS shipment_id
    FROM kien_hang
    WHERE ma=p_id;
END$$

-- sp_fin_void_invoice_allocations: transition_invoice
DROP PROCEDURE IF EXISTS sp_fin_void_invoice_allocations$$
CREATE PROCEDURE sp_fin_void_invoice_allocations(
    IN p_id BIGINT
)
BEGIN
    UPDATE phan_bo_hoa_don SET status='VOID'
    WHERE invoice_id=p_id;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_order_charges: charges
DROP PROCEDURE IF EXISTS sp_fin_order_charges$$
CREATE PROCEDURE sp_fin_order_charges(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM khoan_phai_thu
    WHERE order_id=p_id
    ORDER BY id;
END$$

-- sp_fin_customer_transactions: transactions
DROP PROCEDURE IF EXISTS sp_fin_customer_transactions$$
CREATE PROCEDURE sp_fin_customer_transactions(
    IN p_id BIGINT,
    IN p_limit BIGINT,
    IN p_offset BIGINT
)
BEGIN
    SELECT *
    FROM giao_dich_tien
    WHERE customer_id=p_id
    ORDER BY id DESC LIMIT p_limit OFFSET p_offset;
END$$

-- sp_fin_payment_allocations_ordered: transaction
DROP PROCEDURE IF EXISTS sp_fin_payment_allocations_ordered$$
CREATE PROCEDURE sp_fin_payment_allocations_ordered(
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM phan_bo_thanh_toan
    WHERE payment_id=p_id
    ORDER BY id;
END$$

-- sp_fin_get_invoice_allocation: void_invoice_allocation
DROP PROCEDURE IF EXISTS sp_fin_get_invoice_allocation$$
CREATE PROCEDURE sp_fin_get_invoice_allocation(
    IN p_invoice BIGINT,
    IN p_id BIGINT
)
BEGIN
    SELECT *
    FROM phan_bo_hoa_don
    WHERE invoice_id=p_invoice AND id=p_id;
END$$

-- sp_fin_void_invoice_allocation: void_invoice_allocation
DROP PROCEDURE IF EXISTS sp_fin_void_invoice_allocation$$
CREATE PROCEDURE sp_fin_void_invoice_allocation(
    IN p_id BIGINT
)
BEGIN
    UPDATE phan_bo_hoa_don SET status='VOID'
    WHERE id=p_id;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_purchase_shipments: shipments
DROP PROCEDURE IF EXISTS sp_fin_purchase_shipments$$
CREATE PROCEDURE sp_fin_purchase_shipments(
    IN p_id BIGINT
)
BEGIN
    SELECT l.shipment_id,o.ma_don AS order_code,o.trang_thai AS status,o.phi_van_chuyen AS shipping_fee
    FROM lien_ket_van_chuyen l
    JOIN don_hang o ON o.ma=l.shipment_id
    WHERE l.purchase_id=p_id;
END$$

-- sp_fin_get_purchase_shipment: finalize_freight
DROP PROCEDURE IF EXISTS sp_fin_get_purchase_shipment$$
CREATE PROCEDURE sp_fin_get_purchase_shipment(
    IN p_order BIGINT,
    IN p_ship BIGINT
)
BEGIN
    SELECT *
    FROM lien_ket_van_chuyen
    WHERE purchase_id=p_order AND shipment_id=p_ship;
END$$

-- sp_fin_freight_finalization_version: finalize_freight
DROP PROCEDURE IF EXISTS sp_fin_freight_finalization_version$$
CREATE PROCEDURE sp_fin_freight_finalization_version(
    IN p_id BIGINT,
    IN p_version LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    SELECT *
    FROM lich_su_ho_so
    WHERE entity='freight_finalization' AND record_id=p_id AND JSON_UNQUOTE(JSON_EXTRACT(payload,
        '$.version'))=p_version;
END$$

-- sp_fin_set_shipment_freight: finalize_freight
DROP PROCEDURE IF EXISTS sp_fin_set_shipment_freight$$
CREATE PROCEDURE sp_fin_set_shipment_freight(
    IN p_fee DECIMAL(18,2),
    IN p_id BIGINT
)
BEGIN
    UPDATE don_hang SET phi_van_chuyen=p_fee,ngay_cap_nhat=UTC_TIMESTAMP(6)
    WHERE ma=p_id;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_assign_reconciliation_exception: assign_exception
DROP PROCEDURE IF EXISTS sp_fin_assign_reconciliation_exception$$
CREATE PROCEDURE sp_fin_assign_reconciliation_exception(
    IN p_actor BIGINT,
    IN p_reason LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_key LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    UPDATE ngoai_le_doi_soat SET owner_id=p_actor,detail=p_reason
    WHERE source_key=p_key;
    SELECT ROW_COUNT() AS affected_rows;
END$$

-- sp_fin_receivable_customers: receivables_report
DROP PROCEDURE IF EXISTS sp_fin_receivable_customers$$
CREATE PROCEDURE sp_fin_receivable_customers(
    IN p_role LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT,
    IN p_limit BIGINT,
    IN p_offset BIGINT
)
BEGIN
    SELECT ma AS id,ten AS name
    FROM khach_hang
    WHERE (p_role<>'SALE' OR ma_nhan_vien_phu_trach=p_actor)
    ORDER BY ma LIMIT p_limit OFFSET p_offset;
END$$

-- sp_fin_reconciliation_actor: reconcile
DROP PROCEDURE IF EXISTS sp_fin_reconciliation_actor$$
CREATE PROCEDURE sp_fin_reconciliation_actor(
    IN p_id BIGINT
)
BEGIN
    SELECT ma AS id,vai_tro AS role
    FROM nguoi_dung
    WHERE ma=p_id AND trang_thai='ACTIVE' AND vai_tro IN ('ADMIN','MANAGER');
END$$

DELIMITER ;
