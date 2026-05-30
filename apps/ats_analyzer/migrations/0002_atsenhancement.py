from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('ats_analyzer', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='ATSEnhancement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ai_resume_fixes', models.JSONField(default=list)),
                ('ai_rewritten_summary', models.TextField(blank=True)),
                ('ai_missing_keywords_usage', models.JSONField(default=list)),
                ('youtube_resources', models.JSONField(default=list)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('report', models.OneToOneField(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='enhancement',
                    to='ats_analyzer.atsreport'
                )),
            ],
        ),
    ]
