"""
Chatbot Component Module

This module provides a reusable Botpress chatbot component for Streamlit applications.
The chatbot can be rendered in the sidebar or as an embedded widget.
"""

import streamlit as st
import streamlit.components.v1 as components


class BotpressChat:
    """
    Botpress chatbot component for sidebar or embedded positioning.
    """
    
    def __init__(self, config_script_url: str = None):
        """
        Initialize Botpress chatbot component.
        
        Args:
            config_script_url: Optional custom configuration script URL
        """
        self.config_script_url = config_script_url or "https://files.bpcontent.cloud/2026/01/05/03/20260105035545-FBNJ1714.js"
    
    def render_sidebar(self) -> None:
        """
        Render the Botpress chatbot embedded in the sidebar.
        The chatbot is always open and visible in the sidebar.
        """
        # Add sidebar section header
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 💬 Crop AI Assistant")
        
        # The chatbot HTML for sidebar embedding
        chatbot_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                html, body {{
                    margin: 0;
                    padding: 0;
                    background: transparent;
                    overflow: hidden;
                    height: 100%;
                    width: 100%;
                }}
                
                /* Style to make chatbot fit in sidebar */
                #bp-web-widget {{
                    width: 100% !important;
                    height: 100% !important;
                }}
            </style>
        </head>
        <body>
            <script>
                // Auto-open the chatbot when loaded
                window.addEventListener('load', function() {{
                    setTimeout(function() {{
                        if (window.botpress && window.botpress.open) {{
                            window.botpress.open();
                        }}
                    }}, 1000);
                }});
            </script>
            
            <!-- Botpress Scripts -->
            <script src="https://cdn.botpress.cloud/webchat/v3.5/inject.js"></script>
            <script src="{self.config_script_url}"></script>
        </body>
        </html>
        """
        
        # Render chatbot in sidebar with fixed height
        with st.sidebar:
            components.html(chatbot_html, height=400, scrolling=False)
    
    def render(self) -> None:
        """
        Render the Botpress chatbot as a floating button (legacy method).
        For sidebar rendering, use render_sidebar() instead.
        """
        # The chatbot HTML with improved positioning that doesn't block page elements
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
                // Function to inject CSS into parent document to prevent blocking
                function injectParentStyles() {{
                    try {{
                        let parentDoc = window.parent.document;
                        
                        // Check if styles already injected
                        if (parentDoc.getElementById('chatbot-fix-styles')) return;
                        
                        // Create style element
                        let styleEl = parentDoc.createElement('style');
                        styleEl.id = 'chatbot-fix-styles';
                        styleEl.textContent = `
                            /* Make the chatbot iframe container not block other elements */
                            .stHtml:has(iframe[title*="components"]):last-of-type {{
                                position: fixed !important;
                                bottom: 20px !important;
                                right: 20px !important;
                                width: auto !important;
                                height: auto !important;
                                z-index: 999999 !important;
                                pointer-events: none !important;
                                background: transparent !important;
                            }}
                            
                            .stHtml:has(iframe[title*="components"]):last-of-type iframe {{
                                pointer-events: auto !important;
                                width: 400px !important;
                                height: 600px !important;
                            }}
                        `;
                        parentDoc.head.appendChild(styleEl);
                    }} catch(e) {{
                        console.log('Could not inject parent styles:', e);
                    }}
                }}
                
                // Function to position the chatbot container
                function positionChatbot() {{
                    try {{
                        let parentDoc = window.parent.document;
                        
                        // Find this iframe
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
                            let container = thisIframe.closest('.stHtml') || thisIframe.parentElement;
                            
                            if (container) {{
                                // Position container fixed at bottom-right
                                container.style.cssText = `
                                    position: fixed !important;
                                    bottom: 20px !important;
                                    right: 20px !important;
                                    z-index: 999999 !important;
                                    width: auto !important;
                                    height: auto !important;
                                    pointer-events: none !important;
                                    background: transparent !important;
                                `;
                            }}
                            
                            // Style iframe to allow pointer events (for the chatbot itself)
                            thisIframe.style.cssText = `
                                width: 400px !important;
                                height: 600px !important;
                                border: none !important;
                                background: transparent !important;
                                pointer-events: auto !important;
                            `;
                        }}
                    }} catch(e) {{
                        console.log('Could not position chatbot:', e);
                    }}
                }}
                
                // Run positioning
                injectParentStyles();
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
        
        # Render chatbot with height for the chat window
        components.html(chatbot_html, height=600, scrolling=False)
