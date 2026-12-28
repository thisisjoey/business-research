# (index, amount, currency, year, month, kind, where) - figures the company states itself
OWN=[(4166,450e6,'USD',2026,0,'ARR','yc'),(2508,6e6,'USD',2026,0,'ARR','yc'),(1890,2e6,'USD',2026,0,'ARR','yc'),(2103,5e6,'USD',2026,0,'ARR','yc'),(1394,6e6,'USD',2025,0,'run-rate','yc'),(972,428e3,'USD',2025,0,'ARR','yc'),
(3529,621e3,'USD',2021,0,'ARR','yc'),(4275,85e3,'USD',2020,0,'ARR','yc'),(3297,97e3*12,'USD',2021,8,'run-rate','yc'),(3122,130e3*12,'USD',2022,0,'run-rate','yc'),(3239,100e3*12,'USD',2021,0,'run-rate','yc'),(1358,20e3*12,'USD',2025,0,'run-rate','yc'),
(86,840e3,'USD',2026,0,'ARR','yc'),(307,108e3,'USD',2026,0,'ARR','yc'),(226,62e3,'USD',2026,0,'ARR','yc'),(50,750e3,'USD',2026,0,'ARR','yc'),(148,1e6,'USD',2026,0,'ARR','yc'),(92,641e3,'USD',2026,0,'ARR','yc'),(120,9450*12,'USD',2026,0,'run-rate','yc'),(245,23e3*12,'USD',2026,0,'run-rate','yc'),
(193,11e6,'USD',2026,0,'annual revenue','yc'),(95,610e3,'USD',2026,0,'ARR','yc'),(27,2e6,'USD',2026,0,'ARR','yc'),
(2039,100e6,'USD',2026,0,'run-rate','web'),(36796,100e7,'INR',2025,3,'annual revenue','web'),(36728,1164e7,'INR',2025,3,'annual revenue','web'),(8099,500e6,'USD',2026,0,'ARR','web'),(56773,120e6,'USD',2026,0,'annual revenue','web'),(38711,150e6,'USD',2026,0,'run-rate','web'),(24359,1e6,'USD',2026,0,'ARR','web'),(4475,100e7,'INR',2026,0,'ARR','web')]
for i,v,cur,y,m,k,w in OWN:
    u=(R[i][2] or R[i][1]) if w=='yc' else R[i][1]
    if u and not u.startswith('http'): u='https://www.ycombinator.com/companies/'+u
    add(i,cur,v,y,m,k,1.5,'Company statement',u); stat['own']+=1
