#!/usr/bin/env python3
"""
Simple test admin panel to test line break functionality
without bot conflicts
"""

from flask import Flask, request, render_template, jsonify
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'test-key'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        title = request.form.get('title', '')
        description = request.form.get('description', '')
        
        # Log the received content to see what's being processed
        logger.info(f'Received title: {repr(title)}')
        logger.info(f'Received description: {repr(description)}')
        logger.info(f'Description length: {len(description)} characters')
        
        # Check for line breaks in the description
        if '\n' in description:
            lines = description.split('\n')
            logger.info(f'Found {len(lines)} lines:')
            for i, line in enumerate(lines):
                logger.info(f'  Line {i+1}: {repr(line)}')
        else:
            logger.warning('No line breaks found in description!')
        
        # Check for HTML tags
        if '<' in description and '>' in description:
            import re
            tags = re.findall(r'<[^>]+>', description)
            logger.info(f'Found HTML tags: {tags}')
        
        return jsonify({
            'status': 'success',
            'message': f'Received: title="{title}", description={len(description)} chars',
            'description_preview': description[:100] + ('...' if len(description) > 100 else ''),
            'line_count': len(description.split('\n'))
        })
    
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True, port=5003)