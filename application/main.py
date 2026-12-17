import os
from nicegui import ui

ui.label('Clinostat — development workspace').classes('text-h4')
ui.label('Setup check only: no hardware connected')
ui.label(f"Configured gateway: {os.getenv('GATEWAY_HOST', 'simulator')}:{os.getenv('GATEWAY_PORT', '9000')}")
ui.run(host='0.0.0.0', port=8000, show=False, reload=False)
