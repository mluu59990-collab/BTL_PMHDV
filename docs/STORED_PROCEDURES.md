# Stored procedure trong ứng dụng

Tất cả truy cập DB của BE đi qua `CALL`. Route gọi use case, use case gọi port/adapter, adapter gọi procedure. `ProcedureSession` từ chối câu SQL nghiệp vụ viết trực tiếp. CLI migration trong `BE/scripts` là công cụ quản trị, có DDL để cài/chuyển schema.

Bảng được tạo ở `cms_logistics_schema.sql` và `cms_logistics_erp.sql`; các file còn lại định nghĩa thủ tục. Docker chỉ tự cài khi volume MySQL mới. Volume cũ dùng migration, không xóa volume để cập nhật.

| Thủ tục | File SQL |
|---|---|
| `sp_acquire_initial_admin_lock` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_allocate_package_items` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_bootstrap_admin` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_business_write` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_change_password` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_create_customer` | [cms_logistics_customers.sql](../sql/cms_logistics_customers.sql) |
| `sp_create_order` | [cms_logistics_orders.sql](../sql/cms_logistics_orders.sql) |
| `sp_create_package` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_create_session` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_deactivate_customer` | [cms_logistics_customers.sql](../sql/cms_logistics_customers.sql) |
| `sp_fulfillment_actor` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_get_auth_user` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_get_customer` | [cms_logistics_customers.sql](../sql/cms_logistics_customers.sql) |
| `sp_get_money_entry` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_get_order` | [cms_logistics_orders.sql](../sql/cms_logistics_orders.sql) |
| `sp_get_package` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_get_user_for_login` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_get_users` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_get_users_page` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_get_warehouse` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_health` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_insert_order_items` | [cms_logistics_orders.sql](../sql/cms_logistics_orders.sql) |
| `sp_list_customers` | [cms_logistics_customers.sql](../sql/cms_logistics_customers.sql) |
| `sp_list_money_entries` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_list_orders` | [cms_logistics_orders.sql](../sql/cms_logistics_orders.sql) |
| `sp_list_packages` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_list_warehouses` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_lock_fulfillment_order` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_lock_order` | [cms_logistics_orders.sql](../sql/cms_logistics_orders.sql) |
| `sp_lock_password` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_logout_session` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_money_actor` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_order_actor` | [cms_logistics_orders.sql](../sql/cms_logistics_orders.sql) |
| `sp_package_history` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_purchase_amounts` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_purchase_payment_summary` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_record_customer` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_event` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_find` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_get` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_history` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_insert` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_invoice_number` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_link_shipment` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_list` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_money` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_record_purchase_payment` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_record_purchase_shipments` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_shipment` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_shipment_countries` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_shipment_packages` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_record_shipment_payment` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_record_update` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_register_user` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_release_initial_admin_lock` | [cms_logistics_ho_so_procedures.sql](../sql/cms_logistics_ho_so_procedures.sql) |
| `sp_report_orders` | [cms_logistics_reports.sql](../sql/cms_logistics_reports.sql) |
| `sp_report_payments` | [cms_logistics_reports.sql](../sql/cms_logistics_reports.sql) |
| `sp_report_warehouses` | [cms_logistics_reports.sql](../sql/cms_logistics_reports.sql) |
| `sp_rotate_refresh` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_shipment_payment_summary` | [cms_logistics_payments.sql](../sql/cms_logistics_payments.sql) |
| `sp_update_customer` | [cms_logistics_customers.sql](../sql/cms_logistics_customers.sql) |
| `sp_update_order` | [cms_logistics_orders.sql](../sql/cms_logistics_orders.sql) |
| `sp_update_order_status` | [cms_logistics_orders.sql](../sql/cms_logistics_orders.sql) |
| `sp_update_package` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_update_package_status` | [cms_logistics_fulfillment.sql](../sql/cms_logistics_fulfillment.sql) |
| `sp_update_profile` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |
| `sp_update_user_access` | [cms_logistics_procedures.sql](../sql/cms_logistics_procedures.sql) |

Trên DB cũ, những thủ tục nền do root sở hữu được giữ lại. Các thủ tục thu/hoàn mới dùng tên `sp_money_*`, `sp_get_money_entry`, `sp_list_money_entries`, `sp_record_shipment_payment`, `sp_shipment_payment_summary` để tài khoản ứng dụng tự cài được. Một số tên thu/hoàn cũ có thể vẫn nằm trong DB nhưng BE không gọi chúng. Thủ tục của phân hệ công nợ đã bỏ do tài khoản ứng dụng sở hữu được migration xóa.
