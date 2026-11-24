-- Sổ công nợ VND. Chạy sau schema Logistics và cms_logistics_erp.sql.
USE cms_logistics;

CREATE TABLE IF NOT EXISTS lien_ket_van_chuyen (
  shipment_id BIGINT NOT NULL PRIMARY KEY,
  purchase_id BIGINT NOT NULL,
  purchase_entity VARCHAR(40) NOT NULL DEFAULT 'purchase_orders',
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_purchase(purchase_id),
  FOREIGN KEY (purchase_entity,purchase_id) REFERENCES ho_so(entity,id),
  FOREIGN KEY (shipment_id) REFERENCES don_hang(ma),
  CHECK (purchase_entity='purchase_orders')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS khoan_phai_thu (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  order_id BIGINT NOT NULL,
  order_entity VARCHAR(40) NOT NULL DEFAULT 'purchase_orders',
  charge_type VARCHAR(30) NOT NULL,
  amount DECIMAL(18,2) NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'VND',
  source_key VARCHAR(160) NOT NULL UNIQUE,
  source_type VARCHAR(30) NOT NULL,
  source_id BIGINT NULL,
  source_version VARCHAR(80) NOT NULL,
  collection_nature VARCHAR(20) NOT NULL,
  reason VARCHAR(1000) NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'POSTED',
  actor_id BIGINT NOT NULL,
  approved_by BIGINT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY(order_entity,order_id) REFERENCES ho_so(entity,id),
  FOREIGN KEY(actor_id) REFERENCES nguoi_dung(ma),
  FOREIGN KEY(approved_by) REFERENCES nguoi_dung(ma),
  CHECK(order_entity='purchase_orders'),
  CHECK(currency='VND'),
  CHECK(charge_type IN ('GOODS','PURCHASE_SERVICE','FREIGHT','SURCHARGE','DISCOUNT','ADJUSTMENT')),
  CHECK(collection_nature IN ('COLLECTION','SERVICE')),
  CHECK(status IN ('POSTED','PENDING','REJECTED')),
  CHECK(amount<>0 AND (amount>0 OR charge_type IN ('DISCOUNT','ADJUSTMENT') OR (charge_type='FREIGHT' AND source_type='SHIPMENT')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS giao_dich_tien (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  customer_id BIGINT NOT NULL,
  transaction_type VARCHAR(10) NOT NULL,
  amount DECIMAL(18,2) NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'VND',
  status VARCHAR(15) NOT NULL DEFAULT 'PENDING',
  method VARCHAR(20) NOT NULL,
  reference_code VARCHAR(100) NOT NULL,
  idempotency_key VARCHAR(100) NOT NULL UNIQUE,
  legacy_id BIGINT NULL UNIQUE,
  original_receipt_id BIGINT NULL,
  payload_hash CHAR(64) NOT NULL,
  actor_id BIGINT NOT NULL,
  confirmed_by BIGINT NULL,
  reason VARCHAR(1000) NOT NULL,
  occurred_at DATETIME(6) NOT NULL,
  confirmed_at DATETIME(6) NULL,
  reversed_at DATETIME(6) NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_customer(customer_id,status,id),
  FOREIGN KEY(customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY(legacy_id) REFERENCES thanh_toan(ma),
  FOREIGN KEY(original_receipt_id) REFERENCES giao_dich_tien(id),
  FOREIGN KEY(actor_id) REFERENCES nguoi_dung(ma),
  FOREIGN KEY(confirmed_by) REFERENCES nguoi_dung(ma),
  CHECK(amount>0 AND currency='VND'),
  CHECK(transaction_type IN ('RECEIPT','REFUND')),
  CHECK(status IN ('PENDING','CONFIRMED','FAILED','REVERSED')),
  CHECK(method IN ('CASH','BANK_TRANSFER'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS phan_bo_thanh_toan (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  payment_id BIGINT NOT NULL,
  order_id BIGINT NOT NULL,
  order_entity VARCHAR(40) NOT NULL DEFAULT 'purchase_orders',
  amount DECIMAL(18,2) NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'VND',
  request_key VARCHAR(160) NOT NULL,
  actor_id BIGINT NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_request(payment_id,order_id,request_key),
  KEY ix_order(order_id),
  FOREIGN KEY(payment_id) REFERENCES giao_dich_tien(id),
  FOREIGN KEY(order_entity,order_id) REFERENCES ho_so(entity,id),
  FOREIGN KEY(actor_id) REFERENCES nguoi_dung(ma),
  CHECK(amount>0 AND currency='VND' AND order_entity='purchase_orders')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS duyet_cong_no (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  customer_id BIGINT NOT NULL,
  order_id BIGINT NULL,
  order_entity VARCHAR(40) NULL,
  approved_limit DECIMAL(18,2) NOT NULL,
  due_at DATETIME(6) NOT NULL,
  status VARCHAR(15) NOT NULL DEFAULT 'PENDING',
  reason VARCHAR(1000) NOT NULL,
  request_key VARCHAR(100) NOT NULL UNIQUE,
  payload_hash CHAR(64) NOT NULL,
  actor_id BIGINT NOT NULL,
  approver_id BIGINT NULL,
  approved_at DATETIME(6) NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_customer(customer_id,status,due_at),
  FOREIGN KEY(customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY(order_entity,order_id) REFERENCES ho_so(entity,id),
  FOREIGN KEY(actor_id) REFERENCES nguoi_dung(ma),
  FOREIGN KEY(approver_id) REFERENCES nguoi_dung(ma),
  CHECK(approved_limit>0),
  CHECK(status IN ('PENDING','APPROVED','REVOKED')),
  CHECK((order_id IS NULL AND order_entity IS NULL) OR (order_id IS NOT NULL AND order_entity='purchase_orders'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS phan_bo_hoa_don (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  invoice_id BIGINT NOT NULL,
  invoice_entity VARCHAR(40) NOT NULL DEFAULT 'invoices',
  order_id BIGINT NOT NULL,
  order_entity VARCHAR(40) NOT NULL DEFAULT 'purchase_orders',
  amount DECIMAL(18,2) NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'VND',
  collection_nature VARCHAR(20) NOT NULL,
  request_key VARCHAR(100) NOT NULL,
  actor_id BIGINT NOT NULL,
  status VARCHAR(10) NOT NULL DEFAULT 'ACTIVE',
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_invoice_request(invoice_id,order_id,request_key),
  FOREIGN KEY(invoice_entity,invoice_id) REFERENCES ho_so(entity,id),
  FOREIGN KEY(order_entity,order_id) REFERENCES ho_so(entity,id),
  FOREIGN KEY(actor_id) REFERENCES nguoi_dung(ma),
  CHECK(amount>0 AND currency='VND'),
  CHECK(collection_nature IN ('COLLECTION','SERVICE')),
  CHECK(invoice_entity='invoices' AND order_entity='purchase_orders'),
  CHECK(status IN ('ACTIVE','VOID'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS chinh_sach_cong_no (
  customer_id BIGINT PRIMARY KEY,
  require_settlement_on_completion BOOLEAN NOT NULL DEFAULT TRUE,
  require_payment_before_delivery BOOLEAN NOT NULL DEFAULT FALSE,
  purchase_payment_pct DECIMAL(7,4) NOT NULL DEFAULT 0,
  maker_checker_threshold DECIMAL(18,2) NOT NULL DEFAULT 100000000,
  actor_id BIGINT NOT NULL,
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY(customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY(actor_id) REFERENCES nguoi_dung(ma),
  CHECK(purchase_payment_pct>=0 AND purchase_payment_pct<=100),
  CHECK(maker_checker_threshold>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ngoai_le_doi_soat (
  source_key VARCHAR(160) PRIMARY KEY,
  customer_id BIGINT NULL,
  order_id BIGINT NULL,
  kind VARCHAR(40) NOT NULL,
  detail VARCHAR(1000) NOT NULL,
  owner_id BIGINT NULL,
  status VARCHAR(15) NOT NULL DEFAULT 'OPEN',
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY(customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY(owner_id) REFERENCES nguoi_dung(ma),
  CHECK(status IN ('OPEN','RESOLVED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
