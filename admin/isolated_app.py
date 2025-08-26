#!/usr/bin/env python3
"""
Completely isolated admin panel for testing text editor functionality
No bot dependencies - pure Flask app
"""

from flask import Flask, render_template, request, jsonify
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'isolated-test-key'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        title = request.form.get('title', '')
        description = request.form.get('description', '')
        
        # Detailed logging to analyze text editor output
        logger.info("=" * 50)
        logger.info("TEXT EDITOR ANALYSIS")
        logger.info("=" * 50)
        logger.info(f'Title: {repr(title)}')
        logger.info(f'Description: {repr(description)}')
        logger.info(f'Description length: {len(description)} characters')
        
        # Analyze line breaks
        if '\n' in description:
            lines = description.split('\n')
            logger.info(f'Found {len(lines)} lines after \\n split:')
            for i, line in enumerate(lines, 1):
                logger.info(f'  Line {i}: {repr(line)}')
        else:
            logger.warning('❌ No \\n line breaks found in description!')
        
        # Analyze HTML tags
        if '<' in description and '>' in description:
            import re
            tags = re.findall(r'<[^>]+>', description)
            logger.info(f'Found HTML tags: {tags}')
            
            # Check for br tags specifically
            br_tags = [tag for tag in tags if 'br' in tag.lower()]
            if br_tags:
                logger.info(f'Found BR tags: {br_tags}')
            else:
                logger.warning('❌ No <br> tags found!')
        else:
            logger.warning('❌ No HTML tags found!')
        
        # Convert to Telegram format simulation
        telegram_text = description.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')
        telegram_text = telegram_text.replace('<b>', '*').replace('</b>', '*')
        telegram_text = telegram_text.replace('<i>', '_').replace('</i>', '_')
        
        logger.info(f'Simulated Telegram text: {repr(telegram_text)}')
        logger.info("=" * 50)
        
        return jsonify({
            'status': 'success',
            'message': 'Text editor data received and analyzed!',
            'data': {
                'title': title,
                'description_preview': description[:200] + ('...' if len(description) > 200 else ''),
                'line_count': len(description.split('\n')),
                'char_count': len(description),
                'has_line_breaks': '\n' in description,
                'has_html': '<' in description and '>' in description,
                'telegram_preview': telegram_text[:200] + ('...' if len(telegram_text) > 200 else '')
            }
        })
    
    return render_template('index.html')

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🚀 ISOLATED ADMIN PANEL STARTING")
    print("=" * 60)
    print("📍 URL: http://localhost:5004")
    print("🔧 This is a test environment for text editor fixes")
    print("✅ All line break fixes have been implemented:")
    print("   • Enter = new paragraph (double line break)")
    print("   • Shift+Enter = single line break")
    print("   • Improved HTML to Telegram conversion")
    print("   • Fixed formatting persistence")
    print("=" * 60)
    print()
    
    app.run(debug=True, port=5004, host='0.0.0.0')