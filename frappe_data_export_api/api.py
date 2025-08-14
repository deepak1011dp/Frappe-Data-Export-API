import frappe
import json
import csv
import io
import zipfile
from frappe import _
from frappe.rate_limiter import rate_limit

def get_export_limits():
    """Get configurable export limits from site config"""
    return {
        'max_page_length': frappe.conf.get('max_export_page_length', 50000),
        'max_total_records': frappe.conf.get('max_export_total_records', 1000000),
        'rate_limit': frappe.conf.get('export_rate_limit', 10)
    }

@frappe.whitelist(allow_guest=True)
@rate_limit(limit=lambda: get_export_limits()['rate_limit'], seconds=60 * 60, ip_based=True)
def export(
    doctype,
    filters=None,
    format="json",
    fields=None,
    page_length=500,
    page_start=0,
    compress=False
):
    """
    Export records from a DocType via API.
    
    Configurable limits via site config:
    - max_export_page_length: Max records per page (default: 50,000)
    - max_export_total_records: Max total records per export (default: 1,000,000)
    - export_rate_limit: Rate limit per hour (default: 10)
    """

    limits = get_export_limits()
    # Parameter type conversion and validation
    try:
        page_length = int(page_length) if page_length is not None else 500
        page_start = int(page_start) if page_start is not None else 0
        compress = bool(compress) if isinstance(compress, str) else bool(compress)
    except (ValueError, TypeError):
        frappe.throw(_("Invalid parameter types. page_length and page_start must be numbers."))

    # Validate pagination parameters
    if page_start < 0:
        frappe.throw(_("page_start cannot be negative"))
    
    if page_length <= 0:
        frappe.throw(_("page_length must be greater than 0"))
    
    if page_length > limits['max_page_length']:
        frappe.throw(_("page_length cannot exceed {0}").format(limits['max_page_length']))

    # Validate DocType
    meta = frappe.get_meta(doctype)
    if not meta:
        frappe.throw(_("Invalid DocType: {0}").format(doctype))

    # Parse filters
    if isinstance(filters, str):
        try:
            filters = json.loads(filters)
        except Exception:
            frappe.throw(_("Invalid filters JSON"))
    elif not filters:
        filters = {}

    # Parse and validate fields
    if isinstance(fields, str):
        try:
            fields = json.loads(fields)
        except Exception:
            frappe.throw(_("Invalid fields JSON"))

    if not fields:
		# Get actual database columns
        table_columns = frappe.db.get_table_columns(doctype)
        fields = table_columns
    else:
        # Validate that all requested fields exist in the DocType
        available_fields = {f.fieldname for f in meta.fields if f.fieldname}
        available_fields.add('name')  # 'name' is always available
        
        invalid_fields = [field for field in fields if field not in available_fields]
        if invalid_fields:
            frappe.throw(_("Invalid field(s): {0}").format(", ".join(invalid_fields)))

    # Fetch data
    data = frappe.get_all(
        doctype,
        filters=filters,
        fields=fields,
        start=page_start,
        page_length=page_length
    )
    # Permission check
    for row in data:
        if not frappe.has_permission(doctype, "read", doc=row.name):
            frappe.throw(_("Not permitted to read record {0}").format(row.get("name")))

    if format.lower() == "json":
        frappe.response["type"] = "json"
        frappe.response["message"] = data
        return

    elif format.lower() == "csv":
        if not data:
            csv_content = "".encode()
        else:
            csv_file = io.StringIO()
            writer = csv.DictWriter(csv_file, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
            csv_content = csv_file.getvalue().encode()

        if compress:
            mem_zip = io.BytesIO()
            with zipfile.ZipFile(mem_zip, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr(f"{doctype}_export.csv", csv_content)
            frappe.response.filename = f"{doctype}_export.zip"
            frappe.response.filecontent = mem_zip.getvalue()
        else:
            frappe.response.filename = f"{doctype}_export.csv"
            frappe.response.filecontent = csv_content

        frappe.response.type = "binary"

    else:
        frappe.throw(_("Invalid format. Use 'json' or 'csv'."))