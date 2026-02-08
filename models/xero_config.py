# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta, timezone
import requests
import base64
import logging

_logger = logging.getLogger(__name__)


class XeroConfig(models.Model):
    _name = 'xero.config'
    _description = 'Xero Integration Configuration'
    _rec_name = 'company_id'

    company_id = fields.Many2one('res.company', string='Company', required=True, default=lambda self: self.env.company)
    
    # API Credentials
    client_id = fields.Char(string='Client ID', required=True)
    client_secret = fields.Char(string='Client Secret', required=True)
    redirect_uri = fields.Char(string='Redirect URI', default='https://qfinishes2.odoo.com/xero/callback', required=True)
    
    # OAuth Tokens
    access_token = fields.Char(string='Access Token', readonly=True)
    refresh_token = fields.Char(string='Refresh Token', readonly=True)
    token_expires_at = fields.Datetime(string='Token Expires At', readonly=True)
    tenant_id = fields.Char(string='Tenant ID', readonly=True)
    tenant_name = fields.Char(string='Tenant Name', readonly=True)
    
    # Connection Status
    is_connected = fields.Boolean(string='Connected', compute='_compute_is_connected', store=False)
    connection_status = fields.Char(string='Connection Status', compute='_compute_connection_status', store=False)
    
    # Sync Settings
    sync_contacts = fields.Boolean(string='Sync Contacts', default=True)
    sync_invoices = fields.Boolean(string='Sync Invoices', default=True)
    sync_payments = fields.Boolean(string='Sync Payments', default=True)
    sync_direction_contacts = fields.Selection([
        ('odoo_to_xero', 'Odoo → Xero'),
        ('xero_to_odoo', 'Xero → Odoo'),
        ('two_way', 'Two-Way'),
    ], string='Contact Sync Direction', default='two_way')
    
    # Last Sync Info
    last_sync_date = fields.Datetime(string='Last Sync Date', readonly=True)
    last_sync_status = fields.Char(string='Last Sync Status', readonly=True)
    
    @api.depends('access_token', 'token_expires_at')
    def _compute_is_connected(self):
        for record in self:
            if record.access_token and record.token_expires_at:
                now = datetime.now(timezone.utc)
                expires = fields.Datetime.from_string(record.token_expires_at)
                if isinstance(expires, str):
                    expires = fields.Datetime.from_string(expires)
                record.is_connected = expires.replace(tzinfo=timezone.utc) > now
            else:
                record.is_connected = False
    
    def _compute_connection_status(self):
        for record in self:
            if record.is_connected:
                record.connection_status = f'Connected to {record.tenant_name or "Xero"}'
            elif record.access_token:
                record.connection_status = 'Token Expired - Please Reconnect'
            else:
                record.connection_status = 'Not Connected'
    
    def get_authorization_url(self):
        """Generate Xero OAuth authorization URL"""
        self.ensure_one()
        
        auth_url = 'https://login.xero.com/identity/connect/authorize'
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': 'accounting.transactions accounting.contacts offline_access',
            'state': 'xero_auth_state',
        }
        
        url = f"{auth_url}?{'&'.join([f'{k}={v}' for k, v in params.items()])}"
        return {
            'type': 'ir.actions.act_url',
            'url': url,
            'target': 'new',
        }
    
    def exchange_code_for_tokens(self, auth_code):
        """Exchange authorization code for access and refresh tokens"""
        self.ensure_one()
        
        token_url = 'https://identity.xero.com/connect/token'
        
        # Prepare credentials
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        data = {
            'grant_type': 'authorization_code',
            'code': auth_code,
            'redirect_uri': self.redirect_uri,
        }
        
        try:
            response = requests.post(token_url, headers=headers, data=data, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            
            # Store tokens
            self.write({
                'access_token': token_data.get('access_token'),
                'refresh_token': token_data.get('refresh_token'),
                'token_expires_at': fields.Datetime.now() + timedelta(seconds=token_data.get('expires_in', 1800)),
            })
            
            # Get tenant info
            self._get_tenant_info()
            
            return True
        except Exception as e:
            _logger.error(f'Xero token exchange error: {str(e)}')
            raise ValidationError(f'Failed to exchange code for tokens: {str(e)}')
    
    def _refresh_access_token(self):
        """Refresh access token using refresh token"""
        self.ensure_one()
        
        if not self.refresh_token:
            raise ValidationError('No refresh token available. Please reconnect.')
        
        token_url = 'https://identity.xero.com/connect/token'
        
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        data = {
            'grant_type': 'refresh_token',
            'refresh_token': self.refresh_token,
        }
        
        try:
            response = requests.post(token_url, headers=headers, data=data, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            
            self.write({
                'access_token': token_data.get('access_token'),
                'refresh_token': token_data.get('refresh_token', self.refresh_token),
                'token_expires_at': fields.Datetime.now() + timedelta(seconds=token_data.get('expires_in', 1800)),
            })
            
            return True
        except Exception as e:
            _logger.error(f'Xero token refresh error: {str(e)}')
            # If refresh fails, clear tokens
            self.write({
                'access_token': False,
                'refresh_token': False,
                'token_expires_at': False,
            })
            raise ValidationError(f'Failed to refresh token: {str(e)}')
    
    def _get_tenant_info(self):
        """Get Xero tenant information"""
        self.ensure_one()
        
        if not self.access_token:
            return
        
        url = 'https://api.xero.com/connections'
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json',
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            connections = response.json()
            if connections:
                connection = connections[0]  # Use first connection
                self.write({
                    'tenant_id': connection.get('tenantId'),
                    'tenant_name': connection.get('tenantName'),
                })
        except Exception as e:
            _logger.error(f'Xero tenant info error: {str(e)}')
    
    def get_valid_access_token(self):
        """Get valid access token, refreshing if necessary"""
        self.ensure_one()
        
        if not self.access_token:
            raise ValidationError('Not connected to Xero. Please connect first.')
        
        # Check if token is expired
        now = datetime.now(timezone.utc)
        expires = fields.Datetime.from_string(self.token_expires_at)
        if isinstance(expires, str):
            expires = fields.Datetime.from_string(expires)
        expires = expires.replace(tzinfo=timezone.utc)
        
        if expires <= now:
            self._refresh_access_token()
        
        return self.access_token
    
    def action_sync_all(self):
        """Manual sync action"""
        self.ensure_one()
        sync_model = self.env['xero.sync']
        results = sync_model.sync_all()
        
        message = "Sync completed:\n"
        for key, value in results.items():
            if isinstance(value, dict):
                message += f"{key}: {value.get('synced', 0)} synced, {len(value.get('errors', []))} errors\n"
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Xero Sync',
                'message': message,
                'type': 'success',
                'sticky': False,
            }
        }
