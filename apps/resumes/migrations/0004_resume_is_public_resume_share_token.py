import uuid
from django.db import migrations, models


def gen_unique_tokens(apps, schema_editor):
    Resume = apps.get_model('resumes', 'Resume')
    for resume in Resume.objects.all():
        resume.share_token = uuid.uuid4()
        resume.save(update_fields=['share_token'])


class Migration(migrations.Migration):

    dependencies = [
        ('resumes', '0003_alter_resume_template'),
    ]

    operations = [
        # Step 1: add share_token as nullable with no unique constraint yet
        migrations.AddField(
            model_name='resume',
            name='share_token',
            field=models.UUIDField(null=True, blank=True),
        ),
        # Step 2: add is_public
        migrations.AddField(
            model_name='resume',
            name='is_public',
            field=models.BooleanField(default=False),
        ),
        # Step 3: fill each existing row with its own unique UUID
        migrations.RunPython(gen_unique_tokens, migrations.RunPython.noop),
        # Step 4: now safely enforce the unique constraint
        migrations.AlterField(
            model_name='resume',
            name='share_token',
            field=models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True),
        ),
    ]