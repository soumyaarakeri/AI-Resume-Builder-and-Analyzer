from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('resumes', '0001_initial'),
    ]
    operations = [
        migrations.AlterField(
            model_name='resume',
            name='template',
            field=models.CharField(
                choices=[
                    ('tech_modern','Tech Modern'),
                    ('tech_minimal','Tech Minimal'),
                    ('data_science','Data Scientist'),
                    ('devops_cloud','DevOps / Cloud'),
                    ('finance_executive','Finance Executive'),
                    ('mba_consulting','MBA / Consulting'),
                    ('startup_growth','Startup / Growth'),
                    ('creative_portfolio','Creative Portfolio'),
                    ('marketing_digital','Digital Marketing'),
                    ('healthcare_clinical','Healthcare / Clinical'),
                    ('academic_research','Academic / Research'),
                    ('classic_professional','Classic Professional'),
                    ('executive_premium','Executive Premium'),
                    # Keep old ones for backward compat
                    ('tech','Tech Pro'),
                    ('corporate','Corporate Elite'),
                    ('minimal','Minimal Clean'),
                    ('creative','Creative Edge'),
                    ('modern','Modern Flow'),
                ],
                default='classic_professional',
                max_length=30
            ),
        ),
        migrations.AlterField(
            model_name='resume',
            name='domain',
            field=models.CharField(
                choices=[
                    ('web_dev','Web Development'),
                    ('data_science','Data Science & ML'),
                    ('devops','DevOps & Cloud'),
                    ('cybersecurity','Cybersecurity'),
                    ('finance','Finance & Banking'),
                    ('mba','MBA & Management'),
                    ('marketing','Digital Marketing'),
                    ('design','UI/UX Design'),
                    ('healthcare','Healthcare & Clinical'),
                    ('research','Academic & Research'),
                ],
                default='web_dev',
                max_length=30
            ),
        ),
    ]
