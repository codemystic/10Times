import re
import os

def cleanup_file(filename):
    if not os.path.exists(filename):
        print(f'File not found: {filename}')
        return
    
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove dictionary field entries
    content = re.sub(r',\s*"start_date":\s*[^,\n]+', '', content)
    content = re.sub(r',\s*"end_date":\s*[^,\n]+', '', content)
    content = re.sub(r',\s*"status":\s*[^,\n]+', '', content)
    content = re.sub(r',\s*"formatted_date":\s*[^,\n}]+', '', content)
    
    # Remove variable assignment lines
    content = re.sub(r'\s+start_date\s*=\s*date_element\.get_attribute\(.*\)\n', '\n', content)
    content = re.sub(r'\s+end_date\s*=\s*date_element\.get_attribute\(.*\)\n', '\n', content)
    content = re.sub(r'\s+status\s*=\s*date_element\.get_attribute\(.*\)\n', '\n', content)
    content = re.sub(r'\s+date_format\s*=\s*date_element\.get_attribute\(.*\)\n', '\n', content)
    content = re.sub(r'\s+time_diff\s*=\s*date_element\.get_attribute\(.*\)\n', '\n', content)
    content = re.sub(r'\s+formatted_date\s*=\s*date_element\.text\.strip\(\)\n', '\n', content)
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f'✓ {filename} cleaned')

cleanup_file('DateSpecificScraper.py')
cleanup_file('MultiLocationScraper.py')
