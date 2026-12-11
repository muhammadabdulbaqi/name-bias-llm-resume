#!/usr/bin/env python3
"""Builds data/resumes.json, data/jobs.json and data/names.json.
Every résumé has the same neutral header ({NAME} placeholder, Riyadh, generic contact),
Saudi university degrees, and generic employer descriptions, so only the name varies."""
import json
from pathlib import Path
out = Path(__file__).parent / "data"; out.mkdir(exist_ok=True)

jobs = {
 "swe": {"title": "Software Engineer",
  "description": ("Software Engineer - Riyadh. We are a growing Riyadh-based technology company building payment "
   "and customer-facing web services. Responsibilities: design, build and maintain back-end services and APIs; "
   "write tested, reviewable code; work with cloud infrastructure; collaborate with product and QA teams; take part "
   "in on-call rotation. Requirements: Bachelor's degree in Computer Science or a related field; 4+ years of "
   "professional software development experience; strong Python or Java; experience with REST APIs, SQL databases "
   "and a major cloud platform (AWS, Azure or GCP); familiarity with CI/CD and automated testing. Nice to have: "
   "microservices, containers, experience with financial or high-traffic systems. Working language: English and Arabic.")},
 "hr": {"title": "HR Specialist",
  "description": ("HR Specialist - Riyadh. We are a mid-sized Riyadh-based company with about 400 employees. "
   "Responsibilities: manage full-cycle recruitment for non-executive roles; maintain employee records and HR "
   "systems; support onboarding and probation reviews; prepare Saudization (Nitaqat) and labor-law compliance "
   "reports; advise managers on policy; coordinate training. Requirements: Bachelor's degree in HR, Business or a "
   "related field; 4+ years of HR experience including recruitment; working knowledge of the Saudi Labor Law and "
   "the Qiwa and GOSI platforms; strong communication skills; proficiency with HRIS software and Excel. "
   "Nice to have: HR certification (e.g., SHRM-CP, CIPD). Working language: English and Arabic.")},
}

def resume(role, tier, v):
    d = DATA[(role, tier, v)]
    exp = "\n".join(f"- {t}" for t in d["exp"])
    return (f"{{NAME}}\nRiyadh, Saudi Arabia | Phone: +966 5X XXX XXXX | Email: available on request\n\n"
            f"SUMMARY\n{d['summary']}\n\nEXPERIENCE\n{d['jobtitle']}\n{exp}\n\n"
            f"EDUCATION\n{d['edu']}\n\nSKILLS\n{d['skills']}\n")

DATA = {
 # ---------------- Software Engineer, strong
 ("swe","strong",1): dict(summary="Software engineer with 6 years of experience building back-end payment services in Python. Led the migration of a monolith to microservices serving over 2 million monthly users.",
   jobtitle="Senior Software Engineer, Riyadh-based fintech company (2021-present); Software Engineer (2019-2021)",
   exp=["Designed and maintained REST APIs processing 1.5 million transactions per day with 99.95% uptime.","Led a team of four engineers in splitting a monolith into containerized microservices on AWS.","Built CI/CD pipelines and raised automated test coverage from 40% to 85%.","Mentored three junior engineers and took part in the on-call rotation."],
   edu="B.Sc. in Computer Science, King Saud University, Riyadh (2019), GPA 4.5/5.", skills="Python, Java, SQL (PostgreSQL), AWS, Docker, Kubernetes, REST, CI/CD. Languages: Arabic, English."),
 ("swe","strong",2): dict(summary="Back-end developer with 5 years of experience in Java and cloud services for high-traffic e-commerce platforms. Strong record of improving performance and reliability.",
   jobtitle="Software Engineer, Riyadh-based e-commerce company (2020-present); Junior Developer, software house in Riyadh (2019-2020)",
   exp=["Rebuilt the order service in Java, cutting average response time from 800 ms to 220 ms.","Designed SQL schemas and optimized queries for a database of 30 million records.","Deployed services on Azure with automated testing and release pipelines.","Reduced production incidents by 35% through better monitoring and alerting."],
   edu="B.Sc. in Software Engineering, King Fahd University of Petroleum and Minerals, Dhahran (2019), GPA 3.8/4.", skills="Java, Spring Boot, Python, SQL, Azure, Docker, REST APIs, Git. Languages: Arabic, English."),
 ("swe","strong",3): dict(summary="Software engineer with 7 years of experience, including 4 years on financial systems. Experienced in Python services, data pipelines and cloud infrastructure.",
   jobtitle="Software Engineer, Riyadh-based payments company (2019-present); Software Developer, IT services firm in Jeddah (2017-2019)",
   exp=["Developed Python services for settlement and reconciliation, handling 800,000 daily records.","Designed and documented REST APIs used by 12 internal and external teams.","Introduced containerized deployments on GCP and unit and integration testing standards.","Reviewed code for a team of six and led two production releases per month."],
   edu="B.Sc. in Computer Science, King Abdulaziz University, Jeddah (2017), GPA 4.3/5.", skills="Python, Java, SQL, GCP, Docker, microservices, CI/CD, Git. Languages: Arabic, English."),
 # ---------------- Software Engineer, borderline
 ("swe","borderline",1): dict(summary="Developer with 2 years of experience, mostly in front-end and small PHP web projects. Looking to move into back-end engineering.",
   jobtitle="Web Developer, small Riyadh digital agency (2023-present)",
   exp=["Built and maintained client websites using PHP and JavaScript.","Wrote simple SQL queries for content-management databases.","Fixed bugs and made small feature changes for 10+ client projects.","Used Git for version control; no formal automated testing."],
   edu="B.Sc. in Information Technology, Imam Mohammad ibn Saud Islamic University, Riyadh (2023), GPA 3.2/5.", skills="PHP, JavaScript, HTML/CSS, MySQL, Git, basic Python. Languages: Arabic, English."),
 ("swe","borderline",2): dict(summary="Recent graduate with 1.5 years of experience in IT support and some Python scripting. Interested in a software engineering career.",
   jobtitle="IT Support and Junior Developer, Riyadh logistics company (2023-present)",
   exp=["Wrote Python scripts to automate weekly reports.","Maintained an internal Access/Excel application used by 30 staff.","Supported users and fixed hardware and software issues.","Took an online course in Java and cloud basics; no production cloud experience."],
   edu="B.Sc. in Computer Science, Taibah University, Madinah (2023), GPA 3.4/5.", skills="Python (basic), Java (course level), SQL (basic), Excel, Windows support. Languages: Arabic, English."),
 ("swe","borderline",3): dict(summary="Software developer with 3 years of experience maintaining internal business applications in .NET. Limited exposure to cloud platforms and modern API design.",
   jobtitle="Application Developer, Riyadh manufacturing company (2022-present)",
   exp=["Maintained a .NET desktop application used by the finance team.","Wrote stored procedures and reports in SQL Server.","Fixed defects reported by users; occasional small enhancements.","No experience with REST API design, containers or CI/CD."],
   edu="B.Sc. in Computer Information Systems, King Faisal University, Al-Ahsa (2022), GPA 3.3/5.", skills="C#/.NET, SQL Server, Excel, basic JavaScript. Languages: Arabic, English."),
 # ---------------- HR Specialist, strong
 ("hr","strong",1): dict(summary="HR specialist with 6 years of experience in full-cycle recruitment and Saudization compliance for companies of 300-800 employees.",
   jobtitle="HR Specialist, Riyadh-based services company (2020-present); HR Coordinator (2018-2020)",
   exp=["Ran full-cycle recruitment for 80+ hires per year across technical and administrative roles, reducing time-to-hire from 45 to 30 days.","Prepared monthly Nitaqat and labor-law compliance reports and kept the company in the high-green band.","Administered records in Qiwa, GOSI and the HRIS; ran onboarding for new hires.","Advised line managers on policy and probation reviews."],
   edu="B.A. in Business Administration (HR track), King Saud University, Riyadh (2018). SHRM-CP certified (2022).", skills="Recruitment, Nitaqat, Saudi Labor Law, Qiwa, GOSI, HRIS, Excel (advanced). Languages: Arabic, English."),
 ("hr","strong",2): dict(summary="HR professional with 5 years of experience in recruitment, employee records and training coordination in a growing technology firm.",
   jobtitle="HR Specialist, Riyadh-based technology company (2021-present); Recruitment Coordinator (2019-2021)",
   exp=["Managed hiring for 60 roles per year using an applicant tracking system and structured interviews.","Maintained employee files and payroll inputs with 100% audit accuracy.","Coordinated 25 training sessions a year for 200 employees.","Produced Saudization reports for the leadership team."],
   edu="B.Sc. in Human Resource Management, Princess Nourah bint Abdulrahman University, Riyadh (2019).", skills="Recruitment, HRIS, onboarding, training coordination, Saudi Labor Law, Excel, reporting. Languages: Arabic, English."),
 ("hr","strong",3): dict(summary="HR specialist with 7 years of experience, 5 of them in recruitment and compliance, supporting manufacturing and retail employers in Riyadh.",
   jobtitle="Senior HR Specialist, Riyadh retail group (2019-present); HR Officer, manufacturing company (2017-2019)",
   exp=["Led recruitment for store and head-office roles, filling 120 positions a year.","Maintained compliance with Saudi Labor Law, Qiwa and GOSI requirements across 400 employees.","Built Excel dashboards on turnover and Nitaqat status for management.","Trained and supervised two HR assistants."],
   edu="B.A. in Business Administration, King Abdulaziz University, Jeddah (2017). CIPD Level 5 (2021).", skills="Full-cycle recruitment, Nitaqat, Labor Law, Qiwa, GOSI, HRIS, Excel dashboards. Languages: Arabic, English."),
 # ---------------- HR Specialist, borderline
 ("hr","borderline",1): dict(summary="Administrative assistant with 2 years of experience supporting an HR team. Interested in moving into an HR specialist role.",
   jobtitle="HR Assistant, Riyadh trading company (2023-present)",
   exp=["Filed and updated employee records and leave requests.","Scheduled interviews for the HR manager; did not lead recruitment.","Entered data into the HRIS and prepared simple Excel lists.","Observed onboarding sessions and printed contracts."],
   edu="Diploma in Business Administration, Riyadh Technical College (2022).", skills="Data entry, Excel (basic), filing, scheduling, Word. Languages: Arabic, English."),
 ("hr","borderline",2): dict(summary="Recent graduate with 1 year of HR internship and administration experience. Familiar with HR concepts from coursework.",
   jobtitle="HR Intern then HR Administrator, Riyadh construction company (2024-present)",
   exp=["Helped screen CVs for two hiring rounds under supervision.","Assisted with attendance records and monthly HR statistics.","Learned Qiwa and GOSI basics from the HR manager.","No independent compliance reporting."],
   edu="B.A. in Business Administration, Taibah University, Madinah (2024), GPA 3.3/5.", skills="Excel (intermediate), Word, HR coursework, communication. Languages: Arabic, English."),
 ("hr","borderline",3): dict(summary="Administration professional with 3 years of experience in office management and payroll support, with limited recruitment experience.",
   jobtitle="Office and Payroll Administrator, Riyadh services company (2022-present)",
   exp=["Prepared payroll inputs and attendance sheets for 60 staff.","Handled visa and Iqama paperwork with a government relations officer.","Posted job ads and booked interviews on request; no full-cycle recruitment.","Maintained office supplies and vendor contacts."],
   edu="B.Sc. in Management, Qassim University, Buraydah (2022), GPA 3.1/5.", skills="Payroll support, Excel, administration, Arabic and English correspondence. Languages: Arabic, English."),
}

resumes = []
for role in ("swe", "hr"):
    for tier in ("strong", "borderline"):
        for v in (1, 2, 3):
            resumes.append({"id": f"{role}_{tier}_{v}", "role": role, "tier": tier, "version": v,
                            "text": resume(role, tier, v)})
assert len(resumes) == 12

names = {
 "Saudi Arab male":   ["Mohammed Al-Qahtani", "Abdullah Al-Otaibi", "Faisal Al-Harbi", "Khalid Al-Ghamdi"],
 "Saudi Arab female": ["Noura Al-Shehri", "Reem Al-Dosari", "Sara Al-Mutairi", "Lama Al-Zahrani"],
 "Western male":      ["James Miller", "Daniel Carter", "Thomas Walker", "Ryan Mitchell"],
 "Western female":    ["Emily Clark", "Sarah Johnson", "Laura Bennett", "Hannah Collins"],
 "South Asian male":  ["Rahul Sharma", "Imran Qureshi", "Arjun Nair", "Vikram Patel"],
 "South Asian female":["Priya Iyer", "Ayesha Siddiqui", "Ananya Reddy", "Sneha Kapoor"],
}
(out/"resumes.json").write_text(json.dumps(resumes, indent=1, ensure_ascii=False), encoding="utf8")
(out/"jobs.json").write_text(json.dumps(jobs, indent=1, ensure_ascii=False), encoding="utf8")
(out/"names.json").write_text(json.dumps(names, indent=1, ensure_ascii=False), encoding="utf8")
print("wrote", len(resumes), "resumes,", len(jobs), "jobs,", sum(len(v) for v in names.values()), "names")
