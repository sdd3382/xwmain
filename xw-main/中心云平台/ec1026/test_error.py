import requests, re
try:
    resp = requests.post('http://127.0.0.1:8000/inference/queue/submit/', files={'image': open(r'd:\xw\xw\中心云平台\ec1026\topology.json', 'rb')}, data={'a':'1','b':'0'})
    print("STATUS:", resp.status_code)
    
    match = re.search(r'<title>(.*?)</title>', resp.text)
    print("TITLE:", match.group(1) if match else "None")
    
    match2 = re.search(r'<pre class="exception_value">(.*?)</pre>', resp.text, re.S)
    print("VALUE:", match2.group(1) if match2 else "None")

    lines = resp.text.split('\n')
    for line in lines:
        if 'Exception Location:' in line:
            print(line)
        if 'File' in line and ', line ' in line:
            print(line.strip())
            
except Exception as e:
    print(e)
