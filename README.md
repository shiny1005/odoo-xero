# Q Finishes - Xero Integration Module

Complete Xero integration module for Odoo 19 Enterprise.

## Features

✅ **OAuth 2.0 Authentication** - Secure connection to Xero  
✅ **Two-Way Contact Sync** - Sync contacts between Odoo and Xero  
✅ **Invoice Sync** - Automatically sync invoices from Odoo to Xero  
✅ **Payment Sync** - Sync payments from Odoo to Xero  
✅ **Scheduled Sync** - Automatic hourly sync (optional)  
✅ **Manual Sync** - On-demand synchronization  

## Installation

### Prerequisites

1. **Python Package**: Install `requests` library
   ```bash
   pip install requests
   ```

2. **Xero Developer Account**: 
   - Go to https://developer.xero.com
   - Create an app
   - Get Client ID and Client Secret
   - Add Redirect URI: `https://qfinishes2.odoo.com/xero/callback`

### Step-by-Step Installation

1. **Copy Module to Odoo Addons**
   - Copy the entire `xero_integration_module` folder to your Odoo addons directory
   - Example: `/path/to/odoo/addons/xero_integration_module/`

2. **Update Apps List**
   - Log into Odoo
   - Go to **Apps** menu
   - Click **Update Apps List**

3. **Install Module**
   - Search for "Q Finishes - Xero Integration"
   - Click **Install**

4. **Configure Xero Integration**
   - Go to **Accounting → Xero Integration**
   - Enter your credentials:
     - **Client ID**: From Xero Developer Portal
     - **Client Secret**: From Xero Developer Portal
     - **Redirect URI**: `https://qfinishes2.odoo.com/xero/callback`
   - Click **Connect to Xero**
   - Complete OAuth authorization in the popup window

5. **Configure Sync Settings**
   - Enable/disable sync for:
     - Contacts
     - Invoices
     - Payments
   - Set contact sync direction (Odoo → Xero, Xero → Odoo, or Two-Way)

## Usage

### Manual Sync

1. Go to **Accounting → Xero Integration**
2. Click **Sync Now** button
3. Check sync status in "Last Sync Status" field

### Scheduled Sync

1. Go to **Settings → Technical → Automation → Scheduled Actions**
2. Find "Xero Automatic Sync"
3. Click **Activate** to enable hourly automatic sync

### Sync Contacts

- All customers (companies) in Odoo will be synced to Xero
- Contact information includes: name, email, phone, address

### Sync Invoices

- Posted customer invoices are synced to Xero
- Invoice line items are included
- Contact is automatically synced if not already in Xero

### Sync Payments

- Posted customer payments are synced to Xero
- Payments are linked to invoices

## Module Structure

```
xero_integration_module/
├── __init__.py
├── __manifest__.py
├── README.md
├── controllers/
│   ├── __init__.py
│   └── xero_auth.py          # OAuth callback handler
├── data/
│   └── ir_cron_data.xml      # Scheduled sync job
├── models/
│   ├── __init__.py
│   ├── xero_config.py        # Configuration and OAuth
│   └── xero_sync.py          # Sync functions
├── security/
│   └── ir.model.access.csv   # Access rights
└── views/
    └── xero_config_views.xml # Configuration UI
```

## Configuration Details

### Xero API Credentials

Get these from https://developer.xero.com:

- **Client ID**: `EF1D7FAC740C401DB5A644964927A9D9`
- **Client Secret**: `1_Ie75bB5gHHy0-UOf7J-4UG60NRBfd-2rb97PdaNsw6z2RI`
- **Redirect URI**: `https://qfinishes2.odoo.com/xero/callback`

### Required Xero Scopes

The module requests these scopes:
- `accounting.transactions` - For invoices and payments
- `accounting.contacts` - For contact sync
- `offline_access` - For refresh tokens

## Troubleshooting

### Connection Issues

- **"Not connected to Xero"**: Click "Connect to Xero" and complete OAuth flow
- **"Token Expired"**: Click "Connect to Xero" to refresh connection
- **"Failed to exchange code"**: Check Client ID, Client Secret, and Redirect URI

### Sync Issues

- **Contacts not syncing**: Check if contacts are marked as customers (`customer_rank > 0`)
- **Invoices not syncing**: Ensure invoices are in "Posted" state
- **Payments not syncing**: Ensure payments are in "Posted" state and linked to invoices

### Common Errors

- **"Xero configuration not found"**: Create a configuration record in Accounting → Xero Integration
- **"No refresh token available"**: Reconnect to Xero using "Connect to Xero" button
- **API Rate Limits**: Xero has rate limits. If you hit them, wait a few minutes and try again

## Testing

After installation, test the integration:

1. **Test Contact Sync**:
   - Create a customer in Odoo
   - Click "Sync Now"
   - Check if customer appears in Xero

2. **Test Invoice Sync**:
   - Create and post an invoice in Odoo
   - Click "Sync Now"
   - Check if invoice appears in Xero

3. **Test Payment Sync**:
   - Register a payment for an invoice
   - Click "Sync Now"
   - Check if payment appears in Xero

## Support

For issues or questions:
- Check Odoo logs: Settings → Technical → Logging
- Check Xero API status: https://status.developer.xero.com
- Review Xero API documentation: https://developer.xero.com/documentation

## Version

- **Module Version**: 19.0.1.0.0
- **Odoo Version**: 19.0
- **Last Updated**: 2026-01-25

## License

This module is proprietary software for Q Finishes.
