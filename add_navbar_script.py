import os

# Script tag to add
script_tag = '''    
    <!-- Navbar Toggle Script -->
    <script src="{{ url_for('static', filename='js/navbar.js') }}"></script>
</body>'''

# List of templates to update
templates = [
    'login.html',
    'register.html',
    'medicines.html',
    'cart.html',
    'prescription.html',
    'chatbot.html',
    'admin.html',
    'admin_medicines.html',
    'admin_prescriptions.html'
]

templates_dir = 'templates'

for template in templates:
    filepath = os.path.join(templates_dir, template)
    
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Only add if not already present
        if 'navbar.js' not in content:
            # Replace closing body tag
            content = content.replace('</body>', script_tag)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print('Updated ' + template)
        else:
            print(template + ' already has navbar.js')
    else:
        print(template + ' not found')

print('\nAll templates updated successfully!')
