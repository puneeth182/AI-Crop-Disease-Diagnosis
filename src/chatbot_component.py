"""
Chatbot Component Module

This module provides a reusable Botpress chatbot component for Streamlit applications.
The chatbot is rendered as a fixed floating bubble at the bottom-right corner.
"""

import streamlit as st
import streamlit.components.v1 as components


class BotpressChat:
    """
    Botpress chatbot component with fixed floating bottom-right positioning.
    """
    
    def __init__(self, config_script_url: str = None):
        """
        Initialize Botpress chatbot component.
        
        Args:
            config_script_url: Optional custom configuration script URL
        """
        self.config_script_url = config_script_url or "https://files.bpcontent.cloud/2026/01/05/03/20260105035545-FBNJ1714.js"
    
    def render(self) -> None:
        """
        Render the Botpress chatbot as a fixed floating button at bottom-right.
        Uses JavaScript to break out of iframe and position at viewport bottom-right.
        """
        # The chatbot HTML that will break out of iframe and position itself fixed
        chatbot_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                html, body {{
                    margin: 0;
                    padding: 0;
                    background: transparent;
                    overflow: visible;
                    height: 100%;
                }}
            </style>
        </head>
        <body>
            <script>
                // Function to position the chatbot container at fixed bottom-right
                function positionChatbot() {{
                    try {{
                        // Get the parent iframe element
                        let currentWindow = window;
                        let parentDoc = window.parent.document;
                        
                        // Find all iframes and locate this one
                        let iframes = parentDoc.querySelectorAll('iframe');
                        let thisIframe = null;
                        
                        for (let iframe of iframes) {{
                            try {{
                                if (iframe.contentWindow === window) {{
                                    thisIframe = iframe;
                                    break;
                                }}
                            }} catch(e) {{}}
                        }}
                        
                        if (thisIframe) {{
                            // Get the parent container (div wrapping the iframe)
                            let container = thisIframe.closest('.stHtml') || thisIframe.parentElement;
                            
                            // Apply fixed positioning to the container
                            if (container) {{
                                container.style.cssText = `
                                    position: fixed !important;
                                    bottom: 20px !important;
                                    right: 20px !important;
                                    z-index: 999999 !important;
                                    width: 420px !important;
                                    height: 620px !important;
                                    pointer-events: auto !important;
                                `;
                            }}
                            
                            // Also style the iframe itself
                            thisIframe.style.cssText = `
                                position: relative !important;
                                width: 100% !important;
                                height: 100% !important;
                                border: none !important;
                                background: transparent !important;
                            `;
                        }}
                    }} catch(e) {{
                        console.log('Could not position chatbot:', e);
                    }}
                }}
                
                // Run positioning after page loads
                window.addEventListener('load', positionChatbot);
                setTimeout(positionChatbot, 500);
                setTimeout(positionChatbot, 1500);
            </script>
            
            <!-- Botpress Scripts -->
            <script src="https://cdn.botpress.cloud/webchat/v3.5/inject.js"></script>
            <script src="{self.config_script_url}"></script>
        </body>
        </html>
        """
        
        # Render chatbot with sufficient height for the chat window
        components.html(chatbot_html, height=400, scrolling=False)
