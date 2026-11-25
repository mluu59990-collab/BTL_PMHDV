-- Thủ tục ánh xạ API sang bảng có kiểu dữ liệu riêng.
USE cms_logistics;
DELIMITER $$

DROP PROCEDURE IF EXISTS sp_business_write$$
CREATE PROCEDURE sp_business_write(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT,
    IN p_code VARCHAR(140) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_status VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT,
    IN p_customer BIGINT,
    IN p_parent BIGINT,
    IN p_data JSON,
    IN p_new BOOLEAN
)
BEGIN
    DECLARE v_kind VARCHAR(140);
    SET v_kind=SUBSTRING_INDEX(p_code,':',1);
    IF p_entity='catalog' AND v_kind='COUNTRY' THEN
        IF p_new THEN
            INSERT INTO quoc_gia(id,code,status,actor_id,created_at,updated_at,name,description)
            SELECT p_id,SUBSTRING_INDEX(p_code,':',-1),p_status,p_actor,COALESCE(CAST(j.restore_created_at AS
                DATETIME(6)),UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),j.name,j.description FROM JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE quoc_gia t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.name=j.name,
                t.description=j.description WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='catalog' AND v_kind='UNIT' THEN
        IF p_new THEN
            INSERT INTO don_vi_tinh(id,code,status,actor_id,created_at,updated_at,name,description)
            SELECT p_id,SUBSTRING_INDEX(p_code,':',-1),p_status,p_actor,COALESCE(CAST(j.restore_created_at AS
                DATETIME(6)),UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),j.name,j.description FROM JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE don_vi_tinh t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.name=j.name,
                t.description=j.description WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='catalog' AND v_kind='CATEGORY' THEN
        IF p_new THEN
            INSERT INTO nhom_san_pham(id,code,status,actor_id,created_at,updated_at,name,description)
            SELECT p_id,SUBSTRING_INDEX(p_code,':',-1),p_status,p_actor,COALESCE(CAST(j.restore_created_at AS
                DATETIME(6)),UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),j.name,j.description FROM JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE nhom_san_pham t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.name=j.name,
                t.description=j.description WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='catalog' AND v_kind='PACKAGE_TYPE' THEN
        IF p_new THEN
            INSERT INTO quy_cach_dong_goi(id,code,status,actor_id,created_at,updated_at,name,description)
            SELECT p_id,SUBSTRING_INDEX(p_code,':',-1),p_status,p_actor,COALESCE(CAST(j.restore_created_at AS
                DATETIME(6)),UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),j.name,j.description FROM JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE quy_cach_dong_goi t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.name=j.name,
                t.description=j.description WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='brand_rights' THEN
        IF p_new THEN
            INSERT INTO uy_quyen_thuong_hieu(id,code,status,actor_id,created_at,updated_at,customer_id,brand,
                grantor,grantee,exporter,importer,authorization_number,valid_from,valid_to,note)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,j.brand,j.grantor,j.grantee,j.exporter,j.importer,j.authorization_number,
                j.valid_from,j.valid_to,j.note FROM JSON_TABLE(p_data,'$' COLUMNS (
    brand VARCHAR(250) PATH '$.brand' NULL ON EMPTY ERROR ON ERROR,
    grantor VARCHAR(250) PATH '$.grantor' NULL ON EMPTY ERROR ON ERROR,
    grantee VARCHAR(250) PATH '$.grantee' NULL ON EMPTY ERROR ON ERROR,
    exporter VARCHAR(250) PATH '$.exporter' NULL ON EMPTY ERROR ON ERROR,
    importer VARCHAR(250) PATH '$.importer' NULL ON EMPTY ERROR ON ERROR,
    authorization_number VARCHAR(250) PATH '$.authorization_number' NULL ON EMPTY ERROR ON ERROR,
    valid_from DATE PATH '$.valid_from' NULL ON EMPTY ERROR ON ERROR,
    valid_to DATE PATH '$.valid_to' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE uy_quyen_thuong_hieu t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    brand VARCHAR(250) PATH '$.brand' NULL ON EMPTY ERROR ON ERROR,
    grantor VARCHAR(250) PATH '$.grantor' NULL ON EMPTY ERROR ON ERROR,
    grantee VARCHAR(250) PATH '$.grantee' NULL ON EMPTY ERROR ON ERROR,
    exporter VARCHAR(250) PATH '$.exporter' NULL ON EMPTY ERROR ON ERROR,
    importer VARCHAR(250) PATH '$.importer' NULL ON EMPTY ERROR ON ERROR,
    authorization_number VARCHAR(250) PATH '$.authorization_number' NULL ON EMPTY ERROR ON ERROR,
    valid_from DATE PATH '$.valid_from' NULL ON EMPTY ERROR ON ERROR,
    valid_to DATE PATH '$.valid_to' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.brand=j.brand,
                t.grantor=j.grantor,
                t.grantee=j.grantee,
                t.exporter=j.exporter,
                t.importer=j.importer,
                t.authorization_number=j.authorization_number,
                t.valid_from=j.valid_from,
                t.valid_to=j.valid_to,
                t.note=j.note WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='products' THEN
        IF p_new THEN
            INSERT INTO san_pham(id,code,status,actor_id,created_at,updated_at,customer_id,name_vi,name_en,
                hs_code,model,description,brand,declared_price_usd,country_code,unit_code,category_code,
                package_type_code,clearance_date,label,lot_code,brand_right_id,active)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,j.name_vi,j.name_en,j.hs_code,j.model,j.description,j.brand,j.declared_price_usd,
                j.country_code,j.unit_code,j.category_code,j.package_type_code,j.clearance_date,j.label,
                j.lot_code,j.brand_right_id,j.active FROM JSON_TABLE(p_data,'$' COLUMNS (
    name_vi VARCHAR(250) PATH '$.name_vi' NULL ON EMPTY ERROR ON ERROR,
    name_en VARCHAR(250) PATH '$.name_en' NULL ON EMPTY ERROR ON ERROR,
    hs_code VARCHAR(12) PATH '$.hs_code' NULL ON EMPTY ERROR ON ERROR,
    model VARCHAR(250) PATH '$.model' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    brand VARCHAR(250) PATH '$.brand' NULL ON EMPTY ERROR ON ERROR,
    declared_price_usd DECIMAL(18,2) PATH '$.declared_price_usd' NULL ON EMPTY ERROR ON ERROR,
    country_code VARCHAR(140) PATH '$.country_code' NULL ON EMPTY ERROR ON ERROR,
    unit_code VARCHAR(140) PATH '$.unit_code' NULL ON EMPTY ERROR ON ERROR,
    category_code VARCHAR(140) PATH '$.category_code' NULL ON EMPTY ERROR ON ERROR,
    package_type_code VARCHAR(140) PATH '$.package_type_code' NULL ON EMPTY ERROR ON ERROR,
    clearance_date DATE PATH '$.clearance_date' NULL ON EMPTY ERROR ON ERROR,
    label TEXT PATH '$.label' NULL ON EMPTY ERROR ON ERROR,
    lot_code VARCHAR(100) PATH '$.lot_code' NULL ON EMPTY ERROR ON ERROR,
    brand_right_id BIGINT PATH '$.brand_right_id' NULL ON EMPTY ERROR ON ERROR,
    active BOOLEAN PATH '$.active' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE san_pham t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    name_vi VARCHAR(250) PATH '$.name_vi' NULL ON EMPTY ERROR ON ERROR,
    name_en VARCHAR(250) PATH '$.name_en' NULL ON EMPTY ERROR ON ERROR,
    hs_code VARCHAR(12) PATH '$.hs_code' NULL ON EMPTY ERROR ON ERROR,
    model VARCHAR(250) PATH '$.model' NULL ON EMPTY ERROR ON ERROR,
    description TEXT PATH '$.description' NULL ON EMPTY ERROR ON ERROR,
    brand VARCHAR(250) PATH '$.brand' NULL ON EMPTY ERROR ON ERROR,
    declared_price_usd DECIMAL(18,2) PATH '$.declared_price_usd' NULL ON EMPTY ERROR ON ERROR,
    country_code VARCHAR(140) PATH '$.country_code' NULL ON EMPTY ERROR ON ERROR,
    unit_code VARCHAR(140) PATH '$.unit_code' NULL ON EMPTY ERROR ON ERROR,
    category_code VARCHAR(140) PATH '$.category_code' NULL ON EMPTY ERROR ON ERROR,
    package_type_code VARCHAR(140) PATH '$.package_type_code' NULL ON EMPTY ERROR ON ERROR,
    clearance_date DATE PATH '$.clearance_date' NULL ON EMPTY ERROR ON ERROR,
    label TEXT PATH '$.label' NULL ON EMPTY ERROR ON ERROR,
    lot_code VARCHAR(100) PATH '$.lot_code' NULL ON EMPTY ERROR ON ERROR,
    brand_right_id BIGINT PATH '$.brand_right_id' NULL ON EMPTY ERROR ON ERROR,
    active BOOLEAN PATH '$.active' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.name_vi=j.name_vi,
                t.name_en=j.name_en,
                t.hs_code=j.hs_code,
                t.model=j.model,
                t.description=j.description,
                t.brand=j.brand,
                t.declared_price_usd=j.declared_price_usd,
                t.country_code=j.country_code,
                t.unit_code=j.unit_code,
                t.category_code=j.category_code,
                t.package_type_code=j.package_type_code,
                t.clearance_date=j.clearance_date,
                t.label=j.label,
                t.lot_code=j.lot_code,
                t.brand_right_id=j.brand_right_id,
                t.active=j.active WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='purchase_orders' THEN
        IF p_new THEN
            INSERT INTO don_mua_hang(id,code,status,actor_id,created_at,updated_at,customer_id,kind,note,
                resume_status,last_status_note,quote_cny_to_vnd,quote_purchasing_fee_vnd,
                quote_shipping_fee_vnd,quote_goods_cny,quote_goods_vnd,quote_total_vnd,quote_note,shipment_id)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,j.kind,j.note,j.resume_status,j.last_status_note,j.quote_cny_to_vnd,
                j.quote_purchasing_fee_vnd,j.quote_shipping_fee_vnd,j.quote_goods_cny,j.quote_goods_vnd,
                j.quote_total_vnd,j.quote_note,j.shipment_id FROM JSON_TABLE(p_data,'$' COLUMNS (
    kind VARCHAR(10) PATH '$.kind' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    resume_status VARCHAR(35) PATH '$.resume_status' NULL ON EMPTY ERROR ON ERROR,
    last_status_note TEXT PATH '$.last_status_note' NULL ON EMPTY ERROR ON ERROR,
    quote_cny_to_vnd DECIMAL(14,6) PATH '$.quote.cny_to_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_purchasing_fee_vnd DECIMAL(18,2) PATH '$.quote.purchasing_fee_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_shipping_fee_vnd DECIMAL(18,2) PATH '$.quote.shipping_fee_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_goods_cny DECIMAL(30,2) PATH '$.quote.goods_cny' NULL ON EMPTY ERROR ON ERROR,
    quote_goods_vnd DECIMAL(18,2) PATH '$.quote.goods_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_total_vnd DECIMAL(18,2) PATH '$.quote.total_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_note TEXT PATH '$.quote.note' NULL ON EMPTY ERROR ON ERROR,
    shipment_id BIGINT PATH '$.shipment_id' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE don_mua_hang t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    kind VARCHAR(10) PATH '$.kind' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    resume_status VARCHAR(35) PATH '$.resume_status' NULL ON EMPTY ERROR ON ERROR,
    last_status_note TEXT PATH '$.last_status_note' NULL ON EMPTY ERROR ON ERROR,
    quote_cny_to_vnd DECIMAL(14,6) PATH '$.quote.cny_to_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_purchasing_fee_vnd DECIMAL(18,2) PATH '$.quote.purchasing_fee_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_shipping_fee_vnd DECIMAL(18,2) PATH '$.quote.shipping_fee_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_goods_cny DECIMAL(30,2) PATH '$.quote.goods_cny' NULL ON EMPTY ERROR ON ERROR,
    quote_goods_vnd DECIMAL(18,2) PATH '$.quote.goods_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_total_vnd DECIMAL(18,2) PATH '$.quote.total_vnd' NULL ON EMPTY ERROR ON ERROR,
    quote_note TEXT PATH '$.quote.note' NULL ON EMPTY ERROR ON ERROR,
    shipment_id BIGINT PATH '$.shipment_id' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.kind=j.kind,
                t.note=j.note,
                t.resume_status=j.resume_status,
                t.last_status_note=j.last_status_note,
                t.quote_cny_to_vnd=j.quote_cny_to_vnd,
                t.quote_purchasing_fee_vnd=j.quote_purchasing_fee_vnd,
                t.quote_shipping_fee_vnd=j.quote_shipping_fee_vnd,
                t.quote_goods_cny=j.quote_goods_cny,
                t.quote_goods_vnd=j.quote_goods_vnd,
                t.quote_total_vnd=j.quote_total_vnd,
                t.quote_note=j.quote_note WHERE t.id=p_id;
        END IF;
        DELETE FROM chi_tiet_don_mua WHERE purchase_id=p_id;
        INSERT INTO chi_tiet_don_mua(purchase_id,line_no,product_id,name,quantity,unit_price_cny,note) SELECT
            p_id,j.line_no,j.product_id,j.name,j.quantity,j.unit_price_cny,j.note FROM JSON_TABLE(p_data,
            '$.items[*]' COLUMNS (line_no FOR ORDINALITY,product_id BIGINT PATH '$.product_id' NULL ON EMPTY
            ERROR ON ERROR,
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    quantity INT PATH '$.quantity' NULL ON EMPTY ERROR ON ERROR,
    unit_price_cny DECIMAL(18,2) PATH '$.unit_price_cny' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR)) j;
    ELSEIF p_entity='purchase_tracking' THEN
        IF p_new THEN
            INSERT INTO theo_doi_mua_hang(id,code,status,actor_id,created_at,updated_at,customer_id,
                purchase_id,tracking_code,carrier,tracking_status,occurred_at,location,note)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,p_parent,j.tracking_code,j.carrier,j.tracking_status,
                CAST(REPLACE(REPLACE(SUBSTRING_INDEX(j.occurred_at,'+',1),'Z',''),'T',' ') AS DATETIME(6)),
                j.location,j.note FROM JSON_TABLE(p_data,'$' COLUMNS (
    tracking_code VARCHAR(100) PATH '$.tracking_code' NULL ON EMPTY ERROR ON ERROR,
    carrier VARCHAR(250) PATH '$.carrier' NULL ON EMPTY ERROR ON ERROR,
    tracking_status VARCHAR(250) PATH '$.status' NULL ON EMPTY ERROR ON ERROR,
    occurred_at VARCHAR(40) PATH '$.occurred_at' NULL ON EMPTY ERROR ON ERROR,
    location VARCHAR(250) PATH '$.location' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE theo_doi_mua_hang t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    tracking_code VARCHAR(100) PATH '$.tracking_code' NULL ON EMPTY ERROR ON ERROR,
    carrier VARCHAR(250) PATH '$.carrier' NULL ON EMPTY ERROR ON ERROR,
    tracking_status VARCHAR(250) PATH '$.status' NULL ON EMPTY ERROR ON ERROR,
    occurred_at VARCHAR(40) PATH '$.occurred_at' NULL ON EMPTY ERROR ON ERROR,
    location VARCHAR(250) PATH '$.location' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.tracking_code=j.tracking_code,
                t.carrier=j.carrier,
                t.tracking_status=j.tracking_status,
                t.occurred_at=CAST(REPLACE(REPLACE(SUBSTRING_INDEX(j.occurred_at,'+',1),'Z',''),'T',' ') AS
                    DATETIME(6)),
                t.location=j.location,
                t.note=j.note WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='lcc_fees' THEN
        IF p_new THEN
            INSERT INTO bang_phi_lcc(id,code,status,actor_id,created_at,updated_at,vehicle,amount_vnd,
                effective_date,note)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                j.vehicle,j.amount_vnd,j.effective_date,j.note FROM JSON_TABLE(p_data,'$' COLUMNS (
    vehicle VARCHAR(30) PATH '$.vehicle' NULL ON EMPTY ERROR ON ERROR,
    amount_vnd DECIMAL(18,2) PATH '$.amount_vnd' NULL ON EMPTY ERROR ON ERROR,
    effective_date DATE PATH '$.effective_date' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE bang_phi_lcc t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    vehicle VARCHAR(30) PATH '$.vehicle' NULL ON EMPTY ERROR ON ERROR,
    amount_vnd DECIMAL(18,2) PATH '$.amount_vnd' NULL ON EMPTY ERROR ON ERROR,
    effective_date DATE PATH '$.effective_date' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.vehicle=j.vehicle,
                t.amount_vnd=j.amount_vnd,
                t.effective_date=j.effective_date,
                t.note=j.note WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='trade_partners' THEN
        IF p_new THEN
            INSERT INTO doi_tac(id,code,status,actor_id,created_at,updated_at,customer_id,name,english_name,
                contact,phone,partner_type,tax_code,address,english_address,note,sale_id)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,j.name,j.english_name,j.contact,j.phone,j.partner_type,j.tax_code,j.address,
                j.english_address,j.note,j.sale_id FROM JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    english_name VARCHAR(250) PATH '$.english_name' NULL ON EMPTY ERROR ON ERROR,
    contact VARCHAR(250) PATH '$.contact' NULL ON EMPTY ERROR ON ERROR,
    phone VARCHAR(250) PATH '$.phone' NULL ON EMPTY ERROR ON ERROR,
    partner_type VARCHAR(30) PATH '$.partner_type' NULL ON EMPTY ERROR ON ERROR,
    tax_code VARCHAR(250) PATH '$.tax_code' NULL ON EMPTY ERROR ON ERROR,
    address TEXT PATH '$.address' NULL ON EMPTY ERROR ON ERROR,
    english_address TEXT PATH '$.english_address' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    sale_id BIGINT PATH '$.sale_id' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE doi_tac t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    english_name VARCHAR(250) PATH '$.english_name' NULL ON EMPTY ERROR ON ERROR,
    contact VARCHAR(250) PATH '$.contact' NULL ON EMPTY ERROR ON ERROR,
    phone VARCHAR(250) PATH '$.phone' NULL ON EMPTY ERROR ON ERROR,
    partner_type VARCHAR(30) PATH '$.partner_type' NULL ON EMPTY ERROR ON ERROR,
    tax_code VARCHAR(250) PATH '$.tax_code' NULL ON EMPTY ERROR ON ERROR,
    address TEXT PATH '$.address' NULL ON EMPTY ERROR ON ERROR,
    english_address TEXT PATH '$.english_address' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    sale_id BIGINT PATH '$.sale_id' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.name=j.name,
                t.english_name=j.english_name,
                t.contact=j.contact,
                t.phone=j.phone,
                t.partner_type=j.partner_type,
                t.tax_code=j.tax_code,
                t.address=j.address,
                t.english_address=j.english_address,
                t.note=j.note,
                t.sale_id=j.sale_id WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='invoice_customers' THEN
        IF p_new THEN
            INSERT INTO thong_tin_xuat_hoa_don(id,code,status,actor_id,created_at,updated_at,customer_id,name,
                party_type,tax_code,identity_number,representative,district,address,note)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,j.name,j.party_type,j.tax_code,j.identity_number,j.representative,j.district,
                j.address,j.note FROM JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    party_type VARCHAR(15) PATH '$.party_type' NULL ON EMPTY ERROR ON ERROR,
    tax_code VARCHAR(250) PATH '$.tax_code' NULL ON EMPTY ERROR ON ERROR,
    identity_number VARCHAR(250) PATH '$.identity_number' NULL ON EMPTY ERROR ON ERROR,
    representative VARCHAR(250) PATH '$.representative' NULL ON EMPTY ERROR ON ERROR,
    district VARCHAR(250) PATH '$.district' NULL ON EMPTY ERROR ON ERROR,
    address TEXT PATH '$.address' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE thong_tin_xuat_hoa_don t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    party_type VARCHAR(15) PATH '$.party_type' NULL ON EMPTY ERROR ON ERROR,
    tax_code VARCHAR(250) PATH '$.tax_code' NULL ON EMPTY ERROR ON ERROR,
    identity_number VARCHAR(250) PATH '$.identity_number' NULL ON EMPTY ERROR ON ERROR,
    representative VARCHAR(250) PATH '$.representative' NULL ON EMPTY ERROR ON ERROR,
    district VARCHAR(250) PATH '$.district' NULL ON EMPTY ERROR ON ERROR,
    address TEXT PATH '$.address' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.name=j.name,
                t.party_type=j.party_type,
                t.tax_code=j.tax_code,
                t.identity_number=j.identity_number,
                t.representative=j.representative,
                t.district=j.district,
                t.address=j.address,
                t.note=j.note WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='contracts' THEN
        IF p_new THEN
            INSERT INTO hop_dong(id,code,status,actor_id,created_at,updated_at,customer_id,
                invoice_customer_id,title,issued_on,valid_until,terms,issuer_name,issuer_tax_code,
                issuer_address,note,last_status_note,signed_attachment_id,published_attachment_id,
                customer_attachment_id,customer_snapshot_name,customer_snapshot_party_type,
                customer_snapshot_tax_code,customer_snapshot_representative,customer_snapshot_address)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,p_parent,j.title,j.issued_on,j.valid_until,j.terms,j.issuer_name,j.issuer_tax_code,
                j.issuer_address,j.note,j.last_status_note,j.signed_attachment_id,j.published_attachment_id,
                j.customer_attachment_id,j.customer_snapshot_name,j.customer_snapshot_party_type,
                j.customer_snapshot_tax_code,j.customer_snapshot_representative,j.customer_snapshot_address
                FROM JSON_TABLE(p_data,'$' COLUMNS (
    title VARCHAR(250) PATH '$.title' NULL ON EMPTY ERROR ON ERROR,
    issued_on DATE PATH '$.issued_on' NULL ON EMPTY ERROR ON ERROR,
    valid_until DATE PATH '$.valid_until' NULL ON EMPTY ERROR ON ERROR,
    terms TEXT PATH '$.terms' NULL ON EMPTY ERROR ON ERROR,
    issuer_name VARCHAR(250) PATH '$.issuer_name' NULL ON EMPTY ERROR ON ERROR,
    issuer_tax_code VARCHAR(250) PATH '$.issuer_tax_code' NULL ON EMPTY ERROR ON ERROR,
    issuer_address TEXT PATH '$.issuer_address' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    last_status_note TEXT PATH '$.last_status_note' NULL ON EMPTY ERROR ON ERROR,
    signed_attachment_id BIGINT PATH '$.signed_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    published_attachment_id BIGINT PATH '$.published_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    customer_attachment_id BIGINT PATH '$.customer_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_name VARCHAR(250) PATH '$.invoice_customer.name' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_party_type VARCHAR(15) PATH '$.invoice_customer.party_type' NULL ON EMPTY ERROR ON
        ERROR,
    customer_snapshot_tax_code VARCHAR(250) PATH '$.invoice_customer.tax_code' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_representative VARCHAR(250) PATH '$.invoice_customer.representative' NULL ON EMPTY
        ERROR ON ERROR,
    customer_snapshot_address TEXT PATH '$.invoice_customer.address' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE hop_dong t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    title VARCHAR(250) PATH '$.title' NULL ON EMPTY ERROR ON ERROR,
    issued_on DATE PATH '$.issued_on' NULL ON EMPTY ERROR ON ERROR,
    valid_until DATE PATH '$.valid_until' NULL ON EMPTY ERROR ON ERROR,
    terms TEXT PATH '$.terms' NULL ON EMPTY ERROR ON ERROR,
    issuer_name VARCHAR(250) PATH '$.issuer_name' NULL ON EMPTY ERROR ON ERROR,
    issuer_tax_code VARCHAR(250) PATH '$.issuer_tax_code' NULL ON EMPTY ERROR ON ERROR,
    issuer_address TEXT PATH '$.issuer_address' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    last_status_note TEXT PATH '$.last_status_note' NULL ON EMPTY ERROR ON ERROR,
    signed_attachment_id BIGINT PATH '$.signed_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    published_attachment_id BIGINT PATH '$.published_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    customer_attachment_id BIGINT PATH '$.customer_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_name VARCHAR(250) PATH '$.invoice_customer.name' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_party_type VARCHAR(15) PATH '$.invoice_customer.party_type' NULL ON EMPTY ERROR ON
        ERROR,
    customer_snapshot_tax_code VARCHAR(250) PATH '$.invoice_customer.tax_code' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_representative VARCHAR(250) PATH '$.invoice_customer.representative' NULL ON EMPTY
        ERROR ON ERROR,
    customer_snapshot_address TEXT PATH '$.invoice_customer.address' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.title=j.title,
                t.issued_on=j.issued_on,
                t.valid_until=j.valid_until,
                t.terms=j.terms,
                t.issuer_name=j.issuer_name,
                t.issuer_tax_code=j.issuer_tax_code,
                t.issuer_address=j.issuer_address,
                t.note=j.note,
                t.last_status_note=j.last_status_note,
                t.signed_attachment_id=j.signed_attachment_id,
                t.published_attachment_id=j.published_attachment_id,
                t.customer_attachment_id=j.customer_attachment_id,
                t.customer_snapshot_name=j.customer_snapshot_name,
                t.customer_snapshot_party_type=j.customer_snapshot_party_type,
                t.customer_snapshot_tax_code=j.customer_snapshot_tax_code,
                t.customer_snapshot_representative=j.customer_snapshot_representative,
                t.customer_snapshot_address=j.customer_snapshot_address WHERE t.id=p_id;
        END IF;
    ELSEIF p_entity='customs_entries' THEN
        IF p_new THEN
            INSERT INTO to_khai_hai_quan(id,code,status,actor_id,created_at,updated_at,customer_id,lot_code,
                clearance_date,exporter_id,importer_id,usd_to_vnd,freight_usd,insurance_usd,lcc_vnd,note)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,j.lot_code,j.clearance_date,j.exporter_id,j.importer_id,j.usd_to_vnd,j.freight_usd,
                j.insurance_usd,j.lcc_vnd,j.note FROM JSON_TABLE(p_data,'$' COLUMNS (
    lot_code VARCHAR(100) PATH '$.lot_code' NULL ON EMPTY ERROR ON ERROR,
    clearance_date DATE PATH '$.clearance_date' NULL ON EMPTY ERROR ON ERROR,
    exporter_id BIGINT PATH '$.exporter_id' NULL ON EMPTY ERROR ON ERROR,
    importer_id BIGINT PATH '$.importer_id' NULL ON EMPTY ERROR ON ERROR,
    usd_to_vnd DECIMAL(14,6) PATH '$.usd_to_vnd' NULL ON EMPTY ERROR ON ERROR,
    freight_usd DECIMAL(18,2) PATH '$.freight_usd' NULL ON EMPTY ERROR ON ERROR,
    insurance_usd DECIMAL(18,2) PATH '$.insurance_usd' NULL ON EMPTY ERROR ON ERROR,
    lcc_vnd DECIMAL(18,2) PATH '$.lcc_vnd' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE to_khai_hai_quan t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    lot_code VARCHAR(100) PATH '$.lot_code' NULL ON EMPTY ERROR ON ERROR,
    clearance_date DATE PATH '$.clearance_date' NULL ON EMPTY ERROR ON ERROR,
    exporter_id BIGINT PATH '$.exporter_id' NULL ON EMPTY ERROR ON ERROR,
    importer_id BIGINT PATH '$.importer_id' NULL ON EMPTY ERROR ON ERROR,
    usd_to_vnd DECIMAL(14,6) PATH '$.usd_to_vnd' NULL ON EMPTY ERROR ON ERROR,
    freight_usd DECIMAL(18,2) PATH '$.freight_usd' NULL ON EMPTY ERROR ON ERROR,
    insurance_usd DECIMAL(18,2) PATH '$.insurance_usd' NULL ON EMPTY ERROR ON ERROR,
    lcc_vnd DECIMAL(18,2) PATH '$.lcc_vnd' NULL ON EMPTY ERROR ON ERROR,
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.lot_code=j.lot_code,
                t.clearance_date=j.clearance_date,
                t.exporter_id=j.exporter_id,
                t.importer_id=j.importer_id,
                t.usd_to_vnd=j.usd_to_vnd,
                t.freight_usd=j.freight_usd,
                t.insurance_usd=j.insurance_usd,
                t.lcc_vnd=j.lcc_vnd,
                t.note=j.note WHERE t.id=p_id;
        END IF;
        DELETE FROM chi_tiet_to_khai WHERE customs_id=p_id;
        INSERT INTO chi_tiet_to_khai(customs_id,line_no,product_id,name,name_en,hs_code,unit_code,model,
            quantity,unit_value_usd,import_duty_pct,vat_pct,goods_usd,allocated_freight_insurance_usd,
            customs_value_vnd,import_duty_vnd,vat_vnd) SELECT p_id,j.line_no,j.product_id,j.name,j.name_en,
            j.hs_code,j.unit_code,j.model,j.quantity,j.unit_value_usd,j.import_duty_pct,j.vat_pct,v.goods_usd,
            v.allocated_freight_insurance_usd,v.customs_value_vnd,v.import_duty_vnd,v.vat_vnd FROM
            JSON_TABLE(p_data,'$.items[*]' COLUMNS(line_no FOR ORDINALITY,product_id BIGINT PATH
            '$.product_id' NULL ON EMPTY ERROR ON ERROR,
    name VARCHAR(250) PATH '$.name' NULL ON EMPTY ERROR ON ERROR,
    name_en VARCHAR(250) PATH '$.name_en' NULL ON EMPTY ERROR ON ERROR,
    hs_code VARCHAR(12) PATH '$.hs_code' NULL ON EMPTY ERROR ON ERROR,
    unit_code VARCHAR(140) PATH '$.unit_code' NULL ON EMPTY ERROR ON ERROR,
    model VARCHAR(250) PATH '$.model' NULL ON EMPTY ERROR ON ERROR,
    quantity INT PATH '$.quantity' NULL ON EMPTY ERROR ON ERROR,
    unit_value_usd DECIMAL(18,2) PATH '$.unit_value_usd' NULL ON EMPTY ERROR ON ERROR,
    import_duty_pct DECIMAL(7,4) PATH '$.import_duty_pct' NULL ON EMPTY ERROR ON ERROR,
    vat_pct DECIMAL(7,4) PATH '$.vat_pct' NULL ON EMPTY ERROR ON ERROR)) j JOIN JSON_TABLE(p_data,
        '$.valuation.items[*]' COLUMNS(line_no FOR ORDINALITY,goods_usd DECIMAL(18,2) PATH '$.goods_usd' NULL
        ON EMPTY ERROR ON ERROR,
    allocated_freight_insurance_usd DECIMAL(18,2) PATH '$.allocated_freight_insurance_usd' NULL ON EMPTY
        ERROR ON ERROR,
    customs_value_vnd DECIMAL(18,2) PATH '$.customs_value_vnd' NULL ON EMPTY ERROR ON ERROR,
    import_duty_vnd DECIMAL(18,2) PATH '$.import_duty_vnd' NULL ON EMPTY ERROR ON ERROR,
    vat_vnd DECIMAL(18,2) PATH '$.vat_vnd' NULL ON EMPTY ERROR ON ERROR)) v ON v.line_no=j.line_no;
    ELSEIF p_entity='invoices' THEN
        IF p_new THEN
            INSERT INTO hoa_don(id,code,status,actor_id,created_at,updated_at,customer_id,contract_id,note,
                last_status_note,official_number,issued_on,official_attachment_id,published_attachment_id,
                customer_snapshot_name,customer_snapshot_party_type,customer_snapshot_tax_code,
                customer_snapshot_representative,customer_snapshot_address)
            SELECT p_id,p_code,p_status,p_actor,COALESCE(CAST(j.restore_created_at AS DATETIME(6)),
                UTC_TIMESTAMP(6)),COALESCE(CAST(j.restore_updated_at AS DATETIME(6)),UTC_TIMESTAMP(6)),
                p_customer,p_parent,j.note,j.last_status_note,j.official_number,j.issued_on,
                j.official_attachment_id,j.published_attachment_id,j.customer_snapshot_name,
                j.customer_snapshot_party_type,j.customer_snapshot_tax_code,
                j.customer_snapshot_representative,j.customer_snapshot_address FROM JSON_TABLE(p_data,'$'
                COLUMNS (
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    last_status_note TEXT PATH '$.last_status_note' NULL ON EMPTY ERROR ON ERROR,
    official_number VARCHAR(100) PATH '$.official_number' NULL ON EMPTY ERROR ON ERROR,
    issued_on DATE PATH '$.issued_on' NULL ON EMPTY ERROR ON ERROR,
    official_attachment_id BIGINT PATH '$.official_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    published_attachment_id BIGINT PATH '$.published_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_name VARCHAR(250) PATH '$.invoice_customer.name' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_party_type VARCHAR(15) PATH '$.invoice_customer.party_type' NULL ON EMPTY ERROR ON
        ERROR,
    customer_snapshot_tax_code VARCHAR(250) PATH '$.invoice_customer.tax_code' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_representative VARCHAR(250) PATH '$.invoice_customer.representative' NULL ON EMPTY
        ERROR ON ERROR,
    customer_snapshot_address TEXT PATH '$.invoice_customer.address' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j;
        ELSE
            UPDATE hoa_don t JOIN JSON_TABLE(p_data,'$' COLUMNS (
    note TEXT PATH '$.note' NULL ON EMPTY ERROR ON ERROR,
    last_status_note TEXT PATH '$.last_status_note' NULL ON EMPTY ERROR ON ERROR,
    official_number VARCHAR(100) PATH '$.official_number' NULL ON EMPTY ERROR ON ERROR,
    issued_on DATE PATH '$.issued_on' NULL ON EMPTY ERROR ON ERROR,
    official_attachment_id BIGINT PATH '$.official_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    published_attachment_id BIGINT PATH '$.published_attachment_id' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_name VARCHAR(250) PATH '$.invoice_customer.name' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_party_type VARCHAR(15) PATH '$.invoice_customer.party_type' NULL ON EMPTY ERROR ON
        ERROR,
    customer_snapshot_tax_code VARCHAR(250) PATH '$.invoice_customer.tax_code' NULL ON EMPTY ERROR ON ERROR,
    customer_snapshot_representative VARCHAR(250) PATH '$.invoice_customer.representative' NULL ON EMPTY
        ERROR ON ERROR,
    customer_snapshot_address TEXT PATH '$.invoice_customer.address' NULL ON EMPTY ERROR ON ERROR,
    restore_created_at VARCHAR(40) PATH '$._created_at' NULL ON EMPTY ERROR ON ERROR,
    restore_updated_at VARCHAR(40) PATH '$._updated_at' NULL ON EMPTY ERROR ON ERROR
    )) j ON TRUE
            SET t.status=p_status,
                t.updated_at=UTC_TIMESTAMP(6),
                t.note=j.note,
                t.last_status_note=j.last_status_note,
                t.official_number=j.official_number,
                t.issued_on=j.issued_on,
                t.official_attachment_id=j.official_attachment_id,
                t.published_attachment_id=j.published_attachment_id,
                t.customer_snapshot_name=j.customer_snapshot_name,
                t.customer_snapshot_party_type=j.customer_snapshot_party_type,
                t.customer_snapshot_tax_code=j.customer_snapshot_tax_code,
                t.customer_snapshot_representative=j.customer_snapshot_representative,
                t.customer_snapshot_address=j.customer_snapshot_address WHERE t.id=p_id;
        END IF;
        DELETE FROM chi_tiet_hoa_don WHERE invoice_id=p_id;
        INSERT INTO chi_tiet_hoa_don(invoice_id,line_no,description,quantity,unit_price_vnd,vat_pct) SELECT
            p_id,j.line_no,j.description,j.quantity,j.unit_price_vnd,j.vat_pct FROM JSON_TABLE(p_data,
            '$.items[*]' COLUMNS(line_no FOR ORDINALITY,description VARCHAR(250) PATH '$.description' NULL ON
            EMPTY ERROR ON ERROR,
    quantity INT PATH '$.quantity' NULL ON EMPTY ERROR ON ERROR,
    unit_price_vnd DECIMAL(18,2) PATH '$.unit_price_vnd' NULL ON EMPTY ERROR ON ERROR,
    vat_pct DECIMAL(7,4) PATH '$.vat_pct' NULL ON EMPTY ERROR ON ERROR)) j;
        DELETE FROM hoa_don_to_khai WHERE invoice_id=p_id;
        INSERT INTO hoa_don_to_khai(invoice_id,line_no,customs_id,number,lot_code,snapshot_customs_value_vnd,
            snapshot_import_duty_vnd,snapshot_vat_vnd,snapshot_tax_vnd,snapshot_lcc_vnd,
            snapshot_tax_plus_lcc_vnd,snapshot_goods_usd) SELECT p_id,j.line_no,j.customs_id,j.number,
            j.lot_code,j.snapshot_customs_value_vnd,j.snapshot_import_duty_vnd,j.snapshot_vat_vnd,
            j.snapshot_tax_vnd,j.snapshot_lcc_vnd,j.snapshot_tax_plus_lcc_vnd,j.snapshot_goods_usd FROM
            JSON_TABLE(p_data,'$.reference_snapshot[*]' COLUMNS(line_no FOR ORDINALITY,customs_id BIGINT PATH
            '$.id' NULL ON EMPTY ERROR ON ERROR,
    number VARCHAR(140) PATH '$.number' NULL ON EMPTY ERROR ON ERROR,
    lot_code VARCHAR(100) PATH '$.lot_code' NULL ON EMPTY ERROR ON ERROR,
    snapshot_customs_value_vnd DECIMAL(18,2) PATH '$.valuation.customs_value_vnd' NULL ON EMPTY ERROR ON
        ERROR,
    snapshot_import_duty_vnd DECIMAL(18,2) PATH '$.valuation.import_duty_vnd' NULL ON EMPTY ERROR ON ERROR,
    snapshot_vat_vnd DECIMAL(18,2) PATH '$.valuation.vat_vnd' NULL ON EMPTY ERROR ON ERROR,
    snapshot_tax_vnd DECIMAL(18,2) PATH '$.valuation.tax_vnd' NULL ON EMPTY ERROR ON ERROR,
    snapshot_lcc_vnd DECIMAL(18,2) PATH '$.valuation.lcc_vnd' NULL ON EMPTY ERROR ON ERROR,
    snapshot_tax_plus_lcc_vnd DECIMAL(18,2) PATH '$.valuation.tax_plus_lcc_vnd' NULL ON EMPTY ERROR ON ERROR,
    snapshot_goods_usd DECIMAL(18,2) PATH '$.valuation.goods_usd' NULL ON EMPTY ERROR ON ERROR)) j;
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='UNKNOWN_RECORD_TYPE';
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_record_insert$$
CREATE PROCEDURE sp_record_insert(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_code VARCHAR(140) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_status VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_actor BIGINT,
    IN p_customer BIGINT,
    IN p_parent_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_parent BIGINT,
    IN p_data JSON
)
BEGIN
    DECLARE v_id BIGINT;
    INSERT INTO bo_dem_chung_tu(series,last_number) VALUES('_RECORD_ID',1)
    ON DUPLICATE KEY UPDATE last_number=last_number+1;
    SELECT last_number INTO v_id FROM bo_dem_chung_tu WHERE series='_RECORD_ID' FOR UPDATE;
    CALL sp_business_write(p_entity,v_id,p_code,p_status,p_actor,p_customer,p_parent,p_data,TRUE);
    SELECT v_id AS inserted_id;
END$$

DROP PROCEDURE IF EXISTS sp_record_update$$
CREATE PROCEDURE sp_record_update(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT,
    IN p_status VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_data JSON
)
BEGIN
    DECLARE v_code VARCHAR(140);
    DECLARE v_actor BIGINT;
    DECLARE v_customer BIGINT;
    DECLARE v_parent BIGINT;
    SELECT code,actor_id,customer_id,parent_id INTO v_code,v_actor,v_customer,v_parent
    FROM v_du_lieu_nghiep_vu WHERE entity=p_entity AND id=p_id;
    CALL sp_business_write(p_entity,p_id,v_code,p_status,v_actor,v_customer,v_parent,p_data,FALSE);
END$$

DROP PROCEDURE IF EXISTS sp_record_get$$
CREATE PROCEDURE sp_record_get(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT,
    IN p_lock BOOLEAN
)
BEGIN
    DECLARE v_lock BIGINT;
    DECLARE v_code VARCHAR(140);
    IF p_lock THEN
        SELECT code INTO v_code FROM v_du_lieu_nghiep_vu WHERE entity=p_entity AND id=p_id;
        IF p_entity='catalog' AND SUBSTRING_INDEX(v_code,':',1)='COUNTRY' THEN
            SELECT id INTO v_lock FROM quoc_gia WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='catalog' AND SUBSTRING_INDEX(v_code,':',1)='UNIT' THEN
            SELECT id INTO v_lock FROM don_vi_tinh WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='catalog' AND SUBSTRING_INDEX(v_code,':',1)='CATEGORY' THEN
            SELECT id INTO v_lock FROM nhom_san_pham WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='catalog' AND SUBSTRING_INDEX(v_code,':',1)='PACKAGE_TYPE' THEN
            SELECT id INTO v_lock FROM quy_cach_dong_goi WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='brand_rights' THEN
            SELECT id INTO v_lock FROM uy_quyen_thuong_hieu WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='products' THEN
            SELECT id INTO v_lock FROM san_pham WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='purchase_orders' THEN
            SELECT id INTO v_lock FROM don_mua_hang WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='purchase_tracking' THEN
            SELECT id INTO v_lock FROM theo_doi_mua_hang WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='lcc_fees' THEN
            SELECT id INTO v_lock FROM bang_phi_lcc WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='trade_partners' THEN
            SELECT id INTO v_lock FROM doi_tac WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='invoice_customers' THEN
            SELECT id INTO v_lock FROM thong_tin_xuat_hoa_don WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='contracts' THEN
            SELECT id INTO v_lock FROM hop_dong WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='customs_entries' THEN
            SELECT id INTO v_lock FROM to_khai_hai_quan WHERE id=p_id FOR UPDATE;
        ELSEIF p_entity='invoices' THEN
            SELECT id INTO v_lock FROM hoa_don WHERE id=p_id FOR UPDATE;
        END IF;
    END IF;
    SELECT id,code,status,customer_id,parent_id,actor_id,data,created_at,updated_at FROM v_du_lieu_nghiep_vu
        WHERE entity=p_entity AND id=p_id;
END$$

DROP PROCEDURE IF EXISTS sp_record_find$$
CREATE PROCEDURE sp_record_find(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_code VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    SELECT r.id,r.code,r.status,r.customer_id,r.parent_id,r.actor_id,r.data,r.created_at,r.updated_at FROM
        v_du_lieu_nghiep_vu r WHERE r.entity=p_entity AND r.code=p_code;
END$$

DROP PROCEDURE IF EXISTS sp_record_list$$
CREATE PROCEDURE sp_record_list(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_search LONGTEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_status VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_customer BIGINT,
    IN p_parent BIGINT,
    IN p_sale BIGINT,
    IN p_fields JSON,
    IN p_ranges JSON,
    IN p_hs VARCHAR(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_published BOOLEAN,
    IN p_limit BIGINT,
    IN p_offset BIGINT
)
BEGIN
    SELECT r.id,r.code,r.status,r.customer_id,r.parent_id,r.actor_id,r.data,r.created_at,r.updated_at
    FROM v_du_lieu_nghiep_vu r
    WHERE r.entity=p_entity
      AND (p_search IS NULL OR LOCATE(p_search,r.code)>0 OR LOCATE(p_search,CAST(r.data AS CHAR))>0)
      AND (p_status IS NULL OR r.status=p_status)
      AND (p_customer IS NULL OR r.customer_id=p_customer)
      AND (p_parent IS NULL OR r.parent_id=p_parent)
      AND (p_sale IS NULL OR r.customer_id IS NULL OR EXISTS (
          SELECT 1 FROM khach_hang c WHERE c.ma=r.customer_id AND c.ma_nhan_vien_phu_trach=p_sale))
      AND (p_hs IS NULL OR JSON_CONTAINS(JSON_EXTRACT(r.data,'$.items[*].hs_code'),JSON_QUOTE(p_hs)))
      AND (NOT p_published OR JSON_EXTRACT(r.data,'$.published_attachment_id') IS NOT NULL)
      AND NOT EXISTS (
          SELECT 1 FROM JSON_TABLE(p_fields,'$[*]' COLUMNS (
              field_path VARCHAR(255) PATH '$.path', field_value LONGTEXT PATH '$.value'
          )) f
          WHERE JSON_UNQUOTE(JSON_EXTRACT(r.data,f.field_path)) IS NULL
             OR JSON_UNQUOTE(JSON_EXTRACT(r.data,f.field_path)) COLLATE utf8mb4_unicode_ci
                <> f.field_value COLLATE utf8mb4_unicode_ci)
      AND NOT EXISTS (
          SELECT 1 FROM JSON_TABLE(p_ranges,'$[*]' COLUMNS (
              field_path VARCHAR(255) PATH '$.path',
              lower_bound VARCHAR(40) PATH '$.lower' NULL ON EMPTY,
              upper_bound VARCHAR(40) PATH '$.upper' NULL ON EMPTY
          )) b
          WHERE JSON_UNQUOTE(JSON_EXTRACT(r.data,b.field_path)) IS NULL
             OR (b.lower_bound IS NOT NULL AND JSON_UNQUOTE(JSON_EXTRACT(r.data,b.field_path))
                 COLLATE utf8mb4_unicode_ci < b.lower_bound COLLATE utf8mb4_unicode_ci)
             OR (b.upper_bound IS NOT NULL AND JSON_UNQUOTE(JSON_EXTRACT(r.data,b.field_path))
                 COLLATE utf8mb4_unicode_ci > b.upper_bound COLLATE utf8mb4_unicode_ci))
    ORDER BY r.id DESC LIMIT p_limit OFFSET p_offset;
END$$

DROP PROCEDURE IF EXISTS sp_record_customer$$
CREATE PROCEDURE sp_record_customer(
    IN p_id BIGINT,
    IN p_lock BOOLEAN
)
BEGIN
    IF p_lock THEN
        SELECT ma AS id,dang_hoat_dong AS active,ma_nhan_vien_phu_trach AS sale_id
        FROM khach_hang WHERE ma=p_id FOR UPDATE;
    ELSE
        SELECT ma AS id,dang_hoat_dong AS active,ma_nhan_vien_phu_trach AS sale_id
        FROM khach_hang WHERE ma=p_id;
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_record_event$$
CREATE PROCEDURE sp_record_event(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT,
    IN p_actor BIGINT,
    IN p_action VARCHAR(80) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_payload JSON
)
BEGIN
    INSERT INTO lich_su_ho_so(entity,record_id,actor_id,action,payload)
    VALUES(p_entity,p_id,p_actor,p_action,p_payload);
END$$

DROP PROCEDURE IF EXISTS sp_record_history$$
CREATE PROCEDURE sp_record_history(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT,
    IN p_limit BIGINT,
    IN p_offset BIGINT
)
BEGIN
    SELECT id,actor_id,action,payload,created_at FROM lich_su_ho_so
    WHERE entity=p_entity AND record_id=p_id ORDER BY id DESC LIMIT p_limit OFFSET p_offset;
END$$

DROP PROCEDURE IF EXISTS sp_record_effective_lcc$$
CREATE PROCEDURE sp_record_effective_lcc(
    IN p_vehicle VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_today DATE
)
BEGIN
    SELECT r.id,r.code,r.status,r.customer_id,r.parent_id,r.actor_id,r.data,r.created_at,r.updated_at FROM
        v_du_lieu_nghiep_vu r WHERE r.entity='lcc_fees' AND r.status='ACTIVE'
    AND JSON_UNQUOTE(JSON_EXTRACT(r.data,'$.vehicle'))=p_vehicle
    AND JSON_UNQUOTE(JSON_EXTRACT(r.data,'$.effective_date'))<=p_today
    ORDER BY JSON_UNQUOTE(JSON_EXTRACT(r.data,'$.effective_date')) DESC LIMIT 1;
END$$

DROP PROCEDURE IF EXISTS sp_record_next_number$$
CREATE PROCEDURE sp_record_next_number(
    IN p_series VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    INSERT INTO bo_dem_chung_tu(series,last_number) VALUES(p_series,1)
    ON DUPLICATE KEY UPDATE last_number=last_number+1;
    SELECT last_number FROM bo_dem_chung_tu WHERE series COLLATE utf8mb4_unicode_ci=p_series FOR UPDATE;
END$$

DROP PROCEDURE IF EXISTS sp_record_set_approver$$
CREATE PROCEDURE sp_record_set_approver(
    IN p_user BIGINT,
    IN p_permission VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_enabled BOOLEAN
)
BEGIN
    IF p_enabled THEN
        IF EXISTS(SELECT 1 FROM nguoi_dung WHERE ma=p_user AND trang_thai='ACTIVE') THEN
            INSERT INTO quyen_duyet_chung_tu(user_id,permission) VALUES(p_user,p_permission)
            ON DUPLICATE KEY UPDATE permission=p_permission;
            SELECT 1 AS success;
        ELSE
            SELECT 0 AS success;
        END IF;
    ELSE
        DELETE FROM quyen_duyet_chung_tu WHERE user_id=p_user AND permission COLLATE
            utf8mb4_unicode_ci=p_permission;
        SELECT 1 AS success;
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_record_can_approve$$
CREATE PROCEDURE sp_record_can_approve(
    IN p_user BIGINT,
    IN p_permission VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    SELECT EXISTS(SELECT 1 FROM quyen_duyet_chung_tu WHERE user_id=p_user AND permission COLLATE
        utf8mb4_unicode_ci=p_permission) AS allowed;
END$$

DROP PROCEDURE IF EXISTS sp_record_link_shipment$$
CREATE PROCEDURE sp_record_link_shipment(
    IN p_purchase BIGINT,
    IN p_shipment BIGINT
)
BEGIN
    UPDATE don_mua_hang SET shipment_id=p_shipment WHERE id=p_purchase;
END$$

DROP PROCEDURE IF EXISTS sp_record_shipment$$
CREATE PROCEDURE sp_record_shipment(
    IN p_id BIGINT
)
BEGIN
    SELECT ma AS id,ma_khach_hang AS customer_id,ma_don AS order_code,trang_thai AS status
    FROM don_hang WHERE ma=p_id;
END$$

DROP PROCEDURE IF EXISTS sp_record_purchase_shipments$$
CREATE PROCEDURE sp_record_purchase_shipments(
    IN p_id BIGINT,
    IN p_extended BOOLEAN
)
BEGIN
    IF p_extended THEN
        SELECT o.ma AS id,o.ma_don AS order_code,o.trang_thai AS status FROM don_hang o
        WHERE o.ma IN (SELECT shipment_id FROM lien_ket_van_chuyen WHERE purchase_id=p_id
            UNION SELECT shipment_id FROM don_mua_hang WHERE id=p_id)
        ORDER BY o.ma;
    ELSE
        SELECT o.ma AS id,o.ma_don AS order_code,o.trang_thai AS status FROM don_mua_hang r
        JOIN don_hang o ON o.ma=r.shipment_id WHERE r.id=p_id;
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_record_shipment_packages$$
CREATE PROCEDURE sp_record_shipment_packages(
    IN p_id BIGINT
)
BEGIN
    SELECT ma AS id,ma_van_don AS tracking_code,trang_thai AS status FROM kien_hang
    WHERE ma_don_hang=p_id ORDER BY ma;
END$$

DROP PROCEDURE IF EXISTS sp_record_shipment_countries$$
CREATE PROCEDURE sp_record_shipment_countries(
    IN p_id BIGINT
)
BEGIN
    SELECT DISTINCT w.ma_quoc_gia FROM lich_su_van_chuyen l
    JOIN kho_hang w ON w.ma=l.ma_kho_hang JOIN kien_hang p ON p.ma=l.ma_kien_hang
    WHERE p.ma_don_hang=p_id AND l.trang_thai='IN_WAREHOUSE';
END$$

DROP PROCEDURE IF EXISTS sp_record_invoice_number$$
CREATE PROCEDURE sp_record_invoice_number(
    IN p_id BIGINT,
    IN p_number VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
)
BEGIN
    UPDATE hoa_don SET official_number=p_number WHERE id=p_id;
END$$

DROP PROCEDURE IF EXISTS sp_record_attach$$
CREATE PROCEDURE sp_record_attach(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT,
    IN p_actor BIGINT,
    IN p_name VARCHAR(180) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_media VARCHAR(120) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_content LONGBLOB
)
BEGIN
    INSERT INTO tep_dinh_kem(entity,record_id,actor_id,file_name,media_type,content)
    VALUES(p_entity,p_id,p_actor,p_name,p_media,p_content);
    SELECT LAST_INSERT_ID() AS inserted_id;
END$$

DROP PROCEDURE IF EXISTS sp_record_files$$
CREATE PROCEDURE sp_record_files(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT,
    IN p_limit BIGINT,
    IN p_offset BIGINT
)
BEGIN
    SELECT id,file_name,media_type,OCTET_LENGTH(content) AS size,actor_id,created_at
    FROM tep_dinh_kem WHERE entity=p_entity AND record_id=p_id
    ORDER BY id DESC LIMIT p_limit OFFSET p_offset;
END$$

DROP PROCEDURE IF EXISTS sp_record_file$$
CREATE PROCEDURE sp_record_file(
    IN p_entity VARCHAR(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_id BIGINT,
    IN p_file BIGINT
)
BEGIN
    SELECT id,file_name,media_type,content FROM tep_dinh_kem
    WHERE entity=p_entity AND record_id=p_id AND id=p_file;
END$$

DROP PROCEDURE IF EXISTS sp_acquire_initial_admin_lock$$
CREATE PROCEDURE sp_acquire_initial_admin_lock()
BEGIN
    SELECT GET_LOCK(SHA2(CONCAT(DATABASE(), '-initial-admin'),256),10) AS acquired;
END$$

DROP PROCEDURE IF EXISTS sp_release_initial_admin_lock$$
CREATE PROCEDURE sp_release_initial_admin_lock()
BEGIN
    SELECT RELEASE_LOCK(SHA2(CONCAT(DATABASE(), '-initial-admin'),256)) AS released;
END$$

DROP PROCEDURE IF EXISTS sp_record_advance_sequence$$
CREATE PROCEDURE sp_record_advance_sequence(
    IN p_last BIGINT
)
BEGIN
    INSERT INTO bo_dem_chung_tu(series,last_number) VALUES('_RECORD_ID',p_last) ON DUPLICATE KEY UPDATE
        last_number=GREATEST(last_number,p_last);
END$$

DELIMITER ;
