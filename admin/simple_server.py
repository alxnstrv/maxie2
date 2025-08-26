#!/usr/bin/env python3
"""
Simple HTTP server to test text editor functionality
No external dependencies required
"""

import http.server
import socketserver
import urllib.parse
import json
import os
from pathlib import Path

PORT = 5005

class TextEditorHandler(http.server.SimpleHTTPRequestHandler):
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.serve_html()
        else:
            super().do_GET()
    
    def do_POST(self):
        if self.path == '/':
            self.handle_form_submission()
        else:
            self.send_error(404)
    
    def serve_html(self):
        """Serve the HTML template"""
        try:
            template_path = Path('templates/index.html')
            if template_path.exists():
                with open(template_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
            else:
                self.send_error(404, "Template not found")
        except Exception as e:
            self.send_error(500, f"Error serving template: {e}")
    
    def handle_form_submission(self):
        """Handle form data submission"""
        try:
            # Get content length
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            # Parse form data
            form_data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            
            title = form_data.get('title', [''])[0]
            description = form_data.get('description', [''])[0]
            
            # Log analysis
            print("=" * 60)
            print("📝 TEXT EDITOR ANALYSIS")
            print("=" * 60)
            print(f"Title: {repr(title)}")
            print(f"Description: {repr(description)}")
            print(f"Description length: {len(description)} characters")
            
            # Check for line breaks
            if '\n' in description:
                lines = description.split('\n')
                print(f"✅ Found {len(lines)} lines:")
                for i, line in enumerate(lines, 1):
                    print(f"   Line {i}: {repr(line)}")
            else:
                print("❌ No line breaks found!")
            
            # Check for HTML tags
            if '<' in description and '>' in description:
                import re
                tags = re.findall(r'<[^>]+>', description)
                print(f"✅ Found HTML tags: {tags}")
                
                br_tags = [tag for tag in tags if 'br' in tag.lower()]
                if br_tags:
                    print(f"✅ Found BR tags: {br_tags}")
                else:
                    print("❌ No <br> tags found!")
            else:
                print("❌ No HTML tags found!")
            
            print("=" * 60)
            
            # Send JSON response
            response_data = {
                'status': 'success',
                'message': 'Form submitted successfully!',
                'data': {
                    'title': title,
                    'description_length': len(description),
                    'line_count': len(description.split('\n')),
                    'has_line_breaks': '\n' in description,
                    'has_html': '<' in description and '>' in description
                }
            }
            
            response_json = json.dumps(response_data)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(response_json.encode('utf-8'))
            
        except Exception as e:
            print(f"Error handling form: {e}")
            self.send_error(500, f"Error processing form: {e}")

def main():
    print("\n" + "=" * 60)
    print("🚀 SIMPLE TEXT EDITOR TEST SERVER")
    print("=" * 60)
    print(f"📍 URL: http://localhost:{PORT}")
    print("🔧 Testing text editor line break functionality")
    print("✅ All fixes implemented:")
    print("   • Enter = paragraph break (double line break)")
    print("   • Shift+Enter = single line break") 
    print("   • Improved HTML conversion")
    print("=" * 60)
    print()
    
    # Change to admin directory to serve static files
    os.chdir(Path(__file__).parent)
    
    with socketserver.TCPServer(("", PORT), TextEditorHandler) as httpd:
        print(f"Server running on port {PORT}")
        print("Press Ctrl+C to stop")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped")

if __name__ == "__main__":
    main()