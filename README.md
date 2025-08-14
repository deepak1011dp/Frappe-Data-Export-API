# 📦 Frappe Data Export API

[![Frappe](https://img.shields.io/badge/Frappe-Framework-blue)](https://frappeframework.com)
[![Python](https://img.shields.io/badge/Python-3.10+-green.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Export **any DocType** from your Frappe site via a single API call, with support for:
- ✅ Filters  
- ✅ Pagination  
- ✅ Selective field export  
- ✅ JSON & CSV formats  
- ✅ Optional ZIP compression  
- ✅ Built-in Permission Checks  
- ✅ Comprehensive Edge Case Handling
- ✅ **Configurable Limits** → Adaptable to any dataset size

---

## 🚀 Features
- **REST API Ready** → Works with `frappe.call` or direct HTTP requests.
- **Flexible Queries** → Send filters as JSON.
- **Scalable** → Fetch large datasets in pages with configurable limits.
- **Portable** → Works on any Frappe site without schema changes.
- **Secure** → Respects Frappe's user permissions and built-in rate limiting.
- **Robust** → Handles edge cases like empty datasets, invalid inputs, and permission errors.
- **Production Ready** → Configurable limits for different environments.

---

## 📦 Installation
```bash
# Get the app
bench get-app https://github.com/deepak1011dp/Frappe-Data-Export-API.git

# Install on a site
bench --site yoursite install-app frappe_data_export_api
```

## 🔧 Usage Examples

### Basic JSON Export
```python
# Export User records as JSON
result = frappe.call(
    "frappe_data_export_api.api.export",
    doctype="User",
    filters='{"enabled": 1}',
    format="json"
)
```

### CSV Export with Filters
```python
# Export filtered data as CSV
frappe.call(
    "frappe_data_export_api.api.export",
    doctype="Customer",
    filters='{"customer_type": "Company"}',
    format="csv",
    fields='["name", "customer_name", "customer_type"]'
)
```

### Paginated Export
```python
# Export in batches of 100 records
result = frappe.call(
    "frappe_data_export_api.api.export",
    doctype="Sales Order",
    page_length=100,
    page_start=0,
    format="json"
)
```

### Compressed Export
```python
# Export as compressed ZIP file
frappe.call(
    "frappe_data_export_api.api.export",
    doctype="Item",
    format="csv",
    compress=True
)
```

### Large Dataset Export
```python
# Export large datasets with higher limits
result = frappe.call(
    "frappe_data_export_api.api.export",
    doctype="Your DocType",
    page_length=50000,  # 50k records per page
    page_start=0,
    format="json"
)
```

## 📊 Configurable Limits & Performance

### Default Limits
- **Max Records Per Page**: 50,000 records
- **Max Total Export**: 1,000,000 records (10 lakh)
- **Rate Limit**: 10 requests per hour per IP

### Customizing Limits
Configure limits via site config for different environments:

```python
# In site_config.json or via bench config
{
    "max_export_page_length": 100000,    # 1 lakh per page
    "max_export_total_records": 5000000, # 50 lakh total
    "export_rate_limit": 20              # 20 requests per hour
}
```

### For Massive Exports (10+ Lakh Records)
```python
# Set higher limits for massive exports
frappe.conf.max_export_page_length = 200000  # 2 lakh per page
frappe.conf.max_export_total_records = 10000000  # 1 crore total

# Export massive datasets efficiently
result = frappe.call(
    "frappe_data_export_api.api.export",
    doctype="Your DocType",
    page_length=200000,  # 2 lakh per page
    page_start=0,
    format="json"
)
```

## 🛡️ Security & Edge Cases

The API handles various edge cases and security concerns:

- **Permission Validation** → Checks user permissions for each record
- **Input Validation** → Validates JSON filters, field names, and parameters
- **Parameter Type Conversion** → Automatically converts string parameters to appropriate types
- **Error Handling** → Graceful handling of invalid inputs and database errors
- **Empty Datasets** → Proper handling when no records match filters
- **Field Validation** → Ensures requested fields exist in the DocType
- **Pagination Validation** → Prevents negative page_start and excessive page_length
- **Configurable Limits** → Adaptable limits based on environment and requirements
- **Built-in Rate Limiting** → Uses Frappe's native rate limiting mechanisms

## 🔧 Configuration

### Environment-Specific Limits
The API automatically adapts to your environment:

```python
# Development (smaller limits)
frappe.conf.max_export_page_length = 10000
frappe.conf.max_export_total_records = 100000

# Production (larger limits)
frappe.conf.max_export_page_length = 100000
frappe.conf.max_export_total_records = 5000000

# High-performance (massive limits)
frappe.conf.max_export_page_length = 500000
frappe.conf.max_export_total_records = 10000000
```

### Rate Limiting
Customize rate limiting per environment:
```python
frappe.conf.export_rate_limit = 50  # 50 requests per hour
```

## 📚 API Reference

### Parameters
- `doctype` (str): Target DocType name
- `filters` (str|dict): JSON string or dict of filters
- `format` (str): 'json' or 'csv'
- `fields` (str|list): JSON string or list of fields to export
- `page_length` (int): Records per page (configurable max)
- `page_start` (int): Start index for pagination
- `compress` (bool): Compress CSV output to ZIP

### Response
- **JSON**: Returns list of records
- **CSV**: Returns downloadable file (or ZIP if compressed)

### Configuration Options
- `max_export_page_length`: Maximum records per page (default: 50,000)
- `max_export_total_records`: Maximum total records per export (default: 1,000,000)
- `export_rate_limit`: Rate limit per hour (default: 10)

## 🚀 Getting Started

1. **Install the app** using the installation commands above
2. **Configure limits** based on your environment needs
3. **Start exporting** using the usage examples provided
4. **Scale up** by adjusting configuration for larger datasets
