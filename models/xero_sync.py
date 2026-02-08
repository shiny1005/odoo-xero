# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError
import requests
import json
import logging

_logger = logging.getLogger(__name__)


class XeroSync(models.Model):
    _name = 'xero.sync'
    _description = 'Xero Synchronization'
    
    def _get_xero_config(self):
        """Get Xero configuration"""
        config = self.env['xero.config'].search([('company_id', '=', self.env.company.id)], limit=1)
        if not config:
            raise UserError('Xero configuration not found. Please configure Xero integration first.')
        return config
    
    def sync_contacts_to_xero(self, partner_ids=None):
        """Sync contacts from Odoo to Xero"""
        config = self._get_xero_config()
        
        if not config.sync_contacts:
            return {'status': 'skipped', 'message': 'Contact sync is disabled'}
        
        if not config.is_connected:
            raise UserError('Not connected to Xero. Please connect first.')
        
        access_token = config.get_valid_access_token()
        tenant_id = config.tenant_id
        
        # Get partners to sync
        if partner_ids:
            partners = self.env['res.partner'].browse(partner_ids)
        else:
            partners = self.env['res.partner'].search([
                ('is_company', '=', True),
                ('customer_rank', '>', 0),
            ])
        
        url = f'https://api.xero.com/api.xro/2.0/Contacts'
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Xero-tenant-id': tenant_id,
            'Accept': 'application/json',
            'Content-Type': 'application/json',
        }
        
        synced_count = 0
        errors = []
        
        for partner in partners:
            try:
                # Prepare contact data
                contact_data = {
                    'Name': partner.name,
                    'EmailAddress': partner.email or '',
                    'FirstName': partner.firstname or '',
                    'LastName': partner.lastname or '',
                    'ContactStatus': 'ACTIVE' if partner.active else 'ARCHIVED',
                }
                
                # Add addresses
                if partner.street or partner.city:
                    addresses = []
                    if partner.street:
                        addresses.append({
                            'AddressType': 'STREET',
                            'AddressLine1': partner.street,
                            'City': partner.city or '',
                            'Region': partner.state_id.name if partner.state_id else '',
                            'PostalCode': partner.zip or '',
                            'Country': partner.country_id.name if partner.country_id else '',
                        })
                    contact_data['Addresses'] = addresses
                
                # Add phone numbers
                phones = []
                if partner.phone:
                    phones.append({
                        'PhoneType': 'DEFAULT',
                        'PhoneNumber': partner.phone,
                    })
                if partner.mobile:
                    phones.append({
                        'PhoneType': 'MOBILE',
                        'PhoneNumber': partner.mobile,
                    })
                if phones:
                    contact_data['Phones'] = phones
                
                payload = {
                    'Contacts': [contact_data]
                }
                
                response = requests.post(url, headers=headers, json=payload, timeout=30)
                
                if response.status_code in [200, 201]:
                    synced_count += 1
                else:
                    errors.append(f"{partner.name}: {response.text}")
                    
            except Exception as e:
                _logger.error(f'Xero contact sync error for {partner.name}: {str(e)}')
                errors.append(f"{partner.name}: {str(e)}")
        
        config.write({
            'last_sync_date': fields.Datetime.now(),
            'last_sync_status': f'Synced {synced_count} contacts. Errors: {len(errors)}',
        })
        
        return {
            'status': 'success' if not errors else 'partial',
            'synced': synced_count,
            'errors': errors,
        }
    
    def sync_invoices_to_xero(self, invoice_ids=None):
        """Sync invoices from Odoo to Xero"""
        config = self._get_xero_config()
        
        if not config.sync_invoices:
            return {'status': 'skipped', 'message': 'Invoice sync is disabled'}
        
        if not config.is_connected:
            raise UserError('Not connected to Xero. Please connect first.')
        
        access_token = config.get_valid_access_token()
        tenant_id = config.tenant_id
        
        # Get invoices to sync
        if invoice_ids:
            invoices = self.env['account.move'].browse(invoice_ids)
        else:
            invoices = self.env['account.move'].search([
                ('move_type', '=', 'out_invoice'),
                ('state', '=', 'posted'),
            ])
        
        url = f'https://api.xero.com/api.xro/2.0/Invoices'
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Xero-tenant-id': tenant_id,
            'Accept': 'application/json',
            'Content-Type': 'application/json',
        }
        
        synced_count = 0
        errors = []
        
        for invoice in invoices:
            try:
                # Get or create contact in Xero first
                self.sync_contacts_to_xero([invoice.partner_id.id])
                
                # Prepare invoice data
                invoice_data = {
                    'Type': 'ACCREC',
                    'Contact': {
                        'Name': invoice.partner_id.name,
                    },
                    'Date': invoice.invoice_date.strftime('%Y-%m-%d') if invoice.invoice_date else fields.Date.today().strftime('%Y-%m-%d'),
                    'DueDate': invoice.invoice_date_due.strftime('%Y-%m-%d') if invoice.invoice_date_due else fields.Date.today().strftime('%Y-%m-%d'),
                    'InvoiceNumber': invoice.name,
                    'Reference': invoice.ref or '',
                    'Status': 'AUTHORISED',
                    'LineItems': [],
                }
                
                # Add line items
                for line in invoice.invoice_line_ids:
                    invoice_data['LineItems'].append({
                        'Description': line.name or 'Item',
                        'Quantity': line.quantity,
                        'UnitAmount': line.price_unit,
                        'AccountCode': '200',  # Default revenue account - adjust as needed
                    })
                
                payload = {
                    'Invoices': [invoice_data]
                }
                
                response = requests.post(url, headers=headers, json=payload, timeout=30)
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    if result.get('Invoices'):
                        xero_invoice = result['Invoices'][0]
                        # Store Xero invoice ID in a custom field if you add it
                        # invoice.write({'xero_invoice_id': xero_invoice.get('InvoiceID')})
                    synced_count += 1
                else:
                    errors.append(f"{invoice.name}: {response.text}")
                    
            except Exception as e:
                _logger.error(f'Xero invoice sync error for {invoice.name}: {str(e)}')
                errors.append(f"{invoice.name}: {str(e)}")
        
        config.write({
            'last_sync_date': fields.Datetime.now(),
            'last_sync_status': f'Synced {synced_count} invoices. Errors: {len(errors)}',
        })
        
        return {
            'status': 'success' if not errors else 'partial',
            'synced': synced_count,
            'errors': errors,
        }
    
    def sync_payments_to_xero(self, payment_ids=None):
        """Sync payments from Odoo to Xero"""
        config = self._get_xero_config()
        
        if not config.sync_payments:
            return {'status': 'skipped', 'message': 'Payment sync is disabled'}
        
        if not config.is_connected:
            raise UserError('Not connected to Xero. Please connect first.')
        
        access_token = config.get_valid_access_token()
        tenant_id = config.tenant_id
        
        # Get payments to sync
        if payment_ids:
            payments = self.env['account.payment'].browse(payment_ids)
        else:
            payments = self.env['account.payment'].search([
                ('payment_type', '=', 'inbound'),
                ('state', '=', 'posted'),
            ])
        
        url = f'https://api.xero.com/api.xro/2.0/Payments'
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Xero-tenant-id': tenant_id,
            'Accept': 'application/json',
            'Content-Type': 'application/json',
        }
        
        synced_count = 0
        errors = []
        
        for payment in payments:
            try:
                # Get related invoice
                invoice = payment.reconciled_invoice_ids[:1] if payment.reconciled_invoice_ids else False
                if not invoice:
                    continue
                
                # Prepare payment data
                payment_data = {
                    'Invoice': {
                        'InvoiceID': invoice.xero_invoice_id if hasattr(invoice, 'xero_invoice_id') else '',
                    },
                    'Account': {
                        'Code': '090',  # Default bank account - adjust as needed
                    },
                    'Date': payment.date.strftime('%Y-%m-%d'),
                    'Amount': abs(payment.amount),
                    'Reference': payment.ref or '',
                }
                
                payload = {
                    'Payments': [payment_data]
                }
                
                response = requests.post(url, headers=headers, json=payload, timeout=30)
                
                if response.status_code in [200, 201]:
                    synced_count += 1
                else:
                    errors.append(f"{payment.name}: {response.text}")
                    
            except Exception as e:
                _logger.error(f'Xero payment sync error for {payment.name}: {str(e)}')
                errors.append(f"{payment.name}: {str(e)}")
        
        config.write({
            'last_sync_date': fields.Datetime.now(),
            'last_sync_status': f'Synced {synced_count} payments. Errors: {len(errors)}',
        })
        
        return {
            'status': 'success' if not errors else 'partial',
            'synced': synced_count,
            'errors': errors,
        }
    
    def sync_all(self):
        """Sync all enabled items"""
        results = {}
        
        config = self._get_xero_config()
        
        if config.sync_contacts:
            results['contacts'] = self.sync_contacts_to_xero()
        
        if config.sync_invoices:
            results['invoices'] = self.sync_invoices_to_xero()
        
        if config.sync_payments:
            results['payments'] = self.sync_payments_to_xero()
        
        return results
