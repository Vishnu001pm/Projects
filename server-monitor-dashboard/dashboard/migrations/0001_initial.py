from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="MetricSample",
            fields=[
                ("id", models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name="ID",
                )),
                ("captured_at", models.DateTimeField(auto_now_add=True)),
                ("cpu_percent", models.FloatField(default=0)),
                ("memory_percent", models.FloatField(default=0)),
                ("memory_used_mb", models.FloatField(default=0)),
                ("memory_total_mb", models.FloatField(default=0)),
                ("disk_percent", models.FloatField(default=0)),
                ("disk_used_gb", models.FloatField(default=0)),
                ("disk_total_gb", models.FloatField(default=0)),
                ("uptime_seconds", models.FloatField(default=0)),
                ("cpu_total_ticks", models.BigIntegerField(default=0)),
                ("cpu_idle_ticks", models.BigIntegerField(default=0)),
            ],
            options={
                "ordering": ["-captured_at"],
            },
        ),
    ]
