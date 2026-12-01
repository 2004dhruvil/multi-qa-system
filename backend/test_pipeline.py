import json
import urllib.request
import time

# ── Step 1: Create a test PDF using minimal raw PDF structure ──────
content = """Company Policy FAQ Document

Q: What is the annual leave entitlement for employees?
A: Employees are entitled to 21 days of paid annual leave per calendar year, which increases to 25 days after 5 years of service.

Q: What is the company headquarters address?
A: The company headquarters is located at 123 Innovation Drive, Tech Park, Bangalore - 560001, India.

Q: What is the probation period for new employees?
A: The probation period for all new employees is 6 months from the date of joining.

Q: What is the work-from-home policy?
A: Employees are allowed to work from home up to 3 days per week subject to manager approval.

Q: What is the notice period for resignation?
A: The notice period for resignation is 2 months for regular employees and 3 months for senior management.
"""

# Write as a minimal valid PDF with embedded plain text
def make_pdf(text):
    lines = text.strip().split('\n')
    stream_lines = []
    for line in lines:
        safe = line.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        stream_lines.append(f'({safe}) Tj T*')
    stream = 'BT /F1 11 Tf 50 750 Td 14 TL\n' + '\n'.join(stream_lines) + '\nET'
    stream_bytes = stream.encode('latin-1', errors='replace')
    
    objects = []
    objects.append(b'1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj')
    objects.append(b'2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj')
    objects.append(b'3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj')
    objects.append(b'4 0 obj\n<< /Length ' + str(len(stream_bytes)).encode() + b' >>\nstream\n' + stream_bytes + b'\nendstream\nendobj')
    objects.append(b'5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj')
    
    pdf_bytes = b'%PDF-1.4\n'
    offsets = []
    for obj in objects:
        offsets.append(len(pdf_bytes))
        pdf_bytes += obj + b'\n'
    
    xref_offset = len(pdf_bytes)
    xref = f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'
    for o in offsets:
        xref += f'{o:010d} 00000 n \n'
    pdf_bytes += xref.encode()
    pdf_bytes += f'trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF'.encode()
    return pdf_bytes

with open('test_qa.pdf', 'wb') as f:
    f.write(make_pdf(content))
print('[1] Created test_qa.pdf successfully')

# ── Step 2: Login ──────────────────────────────────────────────────
login_payload = json.dumps({'email': 'testuser@example.com', 'password': 'testpassword123'}).encode()
req = urllib.request.Request(
    'http://localhost:8000/auth/login',
    data=login_payload,
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req) as r:
    token = json.loads(r.read())['access_token']
auth_headers = {'Authorization': 'Bearer ' + token}
print('[2] Logged in successfully. Token acquired.')

# ── Step 3: Upload PDF via multipart/form-data ─────────────────────
BOUNDARY = 'MultiPartBoundary1234567890'
with open('test_qa.pdf', 'rb') as f:
    file_bytes = f.read()

crlf = b'\r\n'
body = b''
body += ('--' + BOUNDARY + '\r\n').encode()
body += b'Content-Disposition: form-data; name="files"; filename="test_qa.pdf"\r\n'
body += b'Content-Type: application/pdf\r\n'
body += crlf
body += file_bytes
body += crlf
body += ('--' + BOUNDARY + '--\r\n').encode()

upload_req = urllib.request.Request(
    'http://localhost:8000/documents/upload',
    data=body,
    headers={
        **auth_headers,
        'Content-Type': 'multipart/form-data; boundary=' + BOUNDARY
    }
)
with urllib.request.urlopen(upload_req) as r:
    upload_res = json.loads(r.read())
    
print('[3] Upload response:')
for doc in upload_res:
    print(f"    filename={doc['filename']}, status={doc['status']}, chunks={doc.get('chunk_count', '?')}")

if not upload_res or upload_res[0]['status'] != 'processed':
    print('ERROR: PDF was not processed successfully. Aborting.')
    exit(1)

# ── Step 4: Ask 2 questions from the PDF ──────────────────────────
time.sleep(1)

test_questions = [
    {
        'question': 'What is the annual leave entitlement for employees?',
        'expected_keyword': '21 days'
    },
    {
        'question': 'What is the notice period for resignation?',
        'expected_keyword': '2 months'
    },
]

all_passed = True
conv_id = None

for test in test_questions:
    q = test['question']
    keyword = test['expected_keyword']
    
    query_payload = json.dumps({'question': q, 'conversation_id': conv_id}).encode()
    query_req = urllib.request.Request(
        'http://localhost:8000/chat/query',
        data=query_payload,
        headers={**auth_headers, 'Content-Type': 'application/json'}
    )
    
    with urllib.request.urlopen(query_req) as r:
        result = json.loads(r.read())
    
    answer = result['answer']
    sources = result.get('sources', [])
    conv_id = result.get('conversation_id')
    
    source_labels = [s['filename'] + ' p.' + str(s['page_number']) for s in sources]
    passed = keyword.lower() in answer.lower()
    all_passed = all_passed and passed
    
    print(f'\n[4] Q: {q}')
    print(f'    A: {answer}')
    print(f'    Sources: {source_labels}')
    print(f'    Expected keyword "{keyword}": {"PASS" if passed else "FAIL"}')

print()
if all_passed:
    print('ALL TESTS PASSED - RAG pipeline is working correctly!')
else:
    print('SOME TESTS FAILED - Check the output above for details.')
