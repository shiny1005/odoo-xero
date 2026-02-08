# Installation Guide - Odoo Enterprise 19 (Cloud)

## For qfinishes2.odoo.com

This guide explains how to install the Xero Integration module on your Odoo Enterprise cloud instance.

---

## Method 1: Upload Module via Odoo Interface (Recommended)

### Step 1: Prepare the Module

1. **Zip the module folder**:
   - Navigate to: `F:\Odoo_scope_automations\code_templates\xero_integration_module\`
   - Select all files and folders inside `xero_integration_module`
   - Create a ZIP file named: `xero_integration_module.zip`
   - **Important**: Zip the CONTENTS of the folder, not the folder itself

### Step 2: Upload to Odoo

1. **Log into Odoo**:
   - Go to: https://qfinishes2.odoo.com
   - Log in with your Developer account

2. **Enable Developer Mode** (if not already enabled):
   - Go to **Settings** (gear icon top right)
   - Scroll to bottom
   - Click **Activate Developer Mode**

3. **Upload Module**:
   - Go to **Apps** menu
   - Click **Upload** button (top right)
   - Select your `xero_integration_module.zip` file
   - Click **Upload**
   - Wait for upload to complete

4. **Update Apps List**:
   - In Apps menu, click **Update Apps List** button
   - Wait for update to complete

5. **Install Module**:
   - Search for: **"Q Finishes - Xero Integration"**
   - Click on the module
   - Click **Install** button
   - Wait for installation to complete

---

## Method 2: Via Odoo.sh (If You Have Access)

If you have Odoo.sh access:

1. **Clone your repository** (if using Git)
2. **Copy module** to your addons directory
3. **Commit and push**:
   ```bash
   git add xero_integration_module/
   git commit -m "Add Xero Integration module"
   git push
   ```
4. **Install via Apps menu** in Odoo

---

## Method 3: Contact Odoo Support (If Upload Not Available)

If you cannot upload modules directly:

1. **Contact Odoo Support**:
   - Email: support@odoo.com
   - Or use the support chat in your Odoo instance

2. **Request Module Upload**:
   - Explain you need to install a custom module
   - Provide the module ZIP file
   - Request they upload it to your instance

3. **After Upload**:
   - Go to Apps → Update Apps List
   - Search and install the module

---

## Method 4: Using Odoo Studio (Alternative - Not Recommended)

If you cannot upload custom modules, you might need to:
- Use Odoo Studio to create similar functionality
- Or request Odoo to enable custom module uploads for your instance

---

## Post-Installation Steps

### 1. Install Python Dependencies

The module requires the `requests` library. Check if it's available:

1. Go to **Settings → Technical → Python Code**
2. Test with:
   ```python
   import requests
   print("Requests library available")
   ```

If not available, contact Odoo support to install it.

### 2. Configure Xero Integration

1. **Go to Xero Integration**:
   - Navigate to: **Accounting → Xero Integration**

2. **Enter Credentials**:
   - **Client ID**: `EF1D7FAC740C401DB5A644964927A9D9`
   - **Client Secret**: `1_Ie75bB5gHHy0-UOf7J-4UG60NRBfd-2rb97PdaNsw6z2RI`
   - **Redirect URI**: `https://qfinishes2.odoo.com/xero/callback`

3. **Connect to Xero**:
   - Click **"Connect to Xero"** button
   - A new window will open
   - Log in to Xero and authorize the connection
   - Window will close automatically when done

4. **Configure Sync Settings**:
   - Enable/disable: Contacts, Invoices, Payments
   - Set sync direction for contacts

### 3. Test the Integration

1. **Test Contact Sync**:
   - Create a test customer in Odoo
   - Go to Xero Integration
   - Click **"Sync Now"**
   - Check if customer appears in Xero

2. **Test Invoice Sync**:
   - Create and post an invoice in Odoo
   - Click **"Sync Now"**
   - Check if invoice appears in Xero

---

## Troubleshooting

### Issue: "Upload" button not visible in Apps

**Solution**:
- Enable Developer Mode: Settings → Activate Developer Mode
- Check if you have Developer role permissions
- Contact Odoo support if still not available

### Issue: Module not appearing after upload

**Solution**:
- Click **Update Apps List** in Apps menu
- Make sure module ZIP contains files directly (not nested in extra folder)
- Check for errors in Settings → Technical → Logging

### Issue: "Module installation failed"

**Solution**:
- Check Odoo logs: Settings → Technical → Logging
- Verify all files are present in the module
- Check for Python syntax errors
- Ensure `requests` library is installed

### Issue: "ImportError: No module named 'requests'"

**Solution**:
- Contact Odoo support to install `requests` library
- Or use Odoo's built-in HTTP client (requires code modification)

### Issue: OAuth callback not working

**Solution**:
- Verify Redirect URI in Xero Developer Portal matches exactly
- Check that the route `/xero/callback` is accessible
- Review Odoo logs for errors

---

## Verification Checklist

After installation, verify:

- [ ] Module appears in Apps list
- [ ] Module is installed (not just available)
- [ ] Menu "Accounting → Xero Integration" appears
- [ ] Can create Xero configuration record
- [ ] Can enter Client ID and Client Secret
- [ ] "Connect to Xero" button works
- [ ] OAuth flow completes successfully
- [ ] Connection status shows "Connected"
- [ ] "Sync Now" button is visible
- [ ] Test sync works (create customer → sync → check Xero)

---

## Important Notes

1. **Always test in TEST database first** (as per your master guide rules)
2. **Take screenshots** of configuration for documentation
3. **Backup database** before installation (if possible)
4. **Check Odoo version compatibility** (module is for Odoo 19.0)

---

## Need Help?

If you encounter issues:
1. Check Odoo logs: Settings → Technical → Logging
2. Review module README.md for detailed information
3. Contact Odoo support for cloud-specific issues
4. Check Xero API status: https://status.developer.xero.com

---

**Last Updated**: 2026-01-25  
**Odoo Version**: 19.0 Enterprise  
**Instance**: qfinishes2.odoo.com
