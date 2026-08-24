import httpx

client = httpx.Client(base_url='http://127.0.0.1:8000')

# 1. Seed demo data
r = client.post('/api/demo/seed')
print('1. Seed Data Response:', r.status_code, r.json())

# 2. Get jobs
jobs = client.get('/api/jobs').json()
print('2. Jobs Count:', len(jobs), '| First Job:', jobs[0]['title'])

# 3. Get resumes
resumes = client.get('/api/resumes').json()
print('3. Resumes Count:', len(resumes), '| First Resume Candidate:', resumes[0]['name'])

# 4. Run Evaluation for Job 1
job_id = jobs[0]['id']
eval_res = client.post('/api/evaluate', json={'job_id': job_id}).json()
print('4. Evaluated Candidates Count:', len(eval_res['results']))
top = eval_res['results'][0]
print('   Top Candidate:', top['candidate_name'], '| Score:', top['fit_score'], '/ 10 | Verdict:', top['verdict'])
print('   Justification:', top['justification'])
print('   Strengths:', top['strengths'])
print('   Gaps:', top['gaps'])
print('   Interview Questions:', top['interview_questions'])

# 5. Update Status
eval_id = top['id']
patch_res = client.patch(f'/api/evaluations/{eval_id}/status', json={'status': 'shortlisted'}).json()
print(f'5. Status Update for Candidate {eval_id}:', patch_res['status'])

# 6. Export CSV
csv_res = client.get(f'/api/export/csv?job_id={job_id}')
print(f'6. CSV Export Status: {csv_res.status_code} | Length: {len(csv_res.text)} bytes')
print('CSV Sample Lines:')
for line in csv_res.text.lstrip('\ufeff').strip().split('\n')[:3]:
    print('  ', line[:100], '...')
