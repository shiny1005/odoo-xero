# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)


class XeroAuthController(http.Controller):
    
    @http.route('/xero/callback', type='http', auth='public', csrf=False)
    def xero_callback(self, **kwargs):
        """Handle Xero OAuth callback"""
        code = kwargs.get('code')
        error = kwargs.get('error')
        
        if error:
            return f"""
            <html>
            <head>
                <title>Xero Connection Error</title>
                <style>
                    body {{ font-family: Arial, sans-serif; padding: 40px; text-align: center; }}
                    h1 {{ color: #d32f2f; }}
                    p {{ color: #666; }}
                </style>
            </head>
            <body>
                <h1>Xero Connection Error</h1>
                <p>Error: {error}</p>
                <p>Description: {kwargs.get('error_description', '')}</p>
                <p>Please close this window and try again.</p>
            </body>
            </html>
            """
        
        if not code:
            return """
            <html>
            <head>
                <title>Xero Connection Error</title>
                <style>
                    body { font-family: Arial, sans-serif; padding: 40px; text-align: center; }
                    h1 { color: #d32f2f; }
                    p { color: #666; }
                </style>
            </head>
            <body>
                <h1>Xero Connection Error</h1>
                <p>No authorization code received from Xero.</p>
                <p>Please close this window and try again.</p>
            </body>
            </html>
            """
        
        try:
            # Get Xero config
            config = request.env['xero.config'].sudo().search([
                ('company_id', '=', request.env.company.id)
            ], limit=1)
            
            if not config:
                return """
                <html>
                <head>
                    <title>Xero Configuration Error</title>
                    <style>
                        body { font-family: Arial, sans-serif; padding: 40px; text-align: center; }
                        h1 { color: #d32f2f; }
                        p { color: #666; }
                    </style>
                </head>
                <body>
                    <h1>Xero Configuration Error</h1>
                    <p>Xero configuration not found. Please configure Xero integration first.</p>
                </body>
                </html>
                """
            
            # Exchange code for tokens
            config.exchange_code_for_tokens(code)
            
            return """
            <html>
            <head>
                <title>Xero Connected</title>
                <style>
                    body { font-family: Arial, sans-serif; padding: 40px; text-align: center; }
                    h1 { color: #4caf50; }
                    p { color: #666; }
                </style>
            </head>
            <body>
                <h1>✓ Xero Connected Successfully!</h1>
                <p>Your Xero account has been connected to Odoo.</p>
                <p>You can close this window and return to Odoo.</p>
                <script>
                    setTimeout(function() {
                        window.close();
                    }, 3000);
                </script>
            </body>
            </html>
            """
            
        except Exception as e:
            _logger.error(f'Xero OAuth error: {str(e)}')
            return f"""
            <html>
            <head>
                <title>Xero Connection Error</title>
                <style>
                    body {{ font-family: Arial, sans-serif; padding: 40px; text-align: center; }}
                    h1 {{ color: #d32f2f; }}
                    p {{ color: #666; }}
                </style>
            </head>
            <body>
                <h1>Xero Connection Error</h1>
                <p>An error occurred: {str(e)}</p>
                <p>Please close this window and try again.</p>
            </body>
            </html>
            """
