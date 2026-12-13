from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("menu_ai", "0001_initial")]
    operations = [
        migrations.AddField(model_name="savedmenu", name="details", field=models.JSONField(blank=True, default=dict)),
        migrations.AddField(model_name="savedmenu", name="position", field=models.PositiveIntegerField(default=0)),
        migrations.AlterModelOptions(name="savedmenu", options={"ordering": ["position", "created_at"]}),
    ]
