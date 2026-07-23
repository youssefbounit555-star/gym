from django.db import migrations, models


FOOD_NAMES = {
    "صدر دجاج": ("Chicken breast", "Blanc de poulet"),
    "أرز أبيض": ("White rice", "Riz blanc"),
    "شوفان": ("Oats", "Avoine"),
    "Greek Yogurt": ("Greek yogurt", "Yaourt grec"),
    "بيض كامل": ("Whole eggs", "Oeufs entiers"),
    "تونة معلبة": ("Canned tuna", "Thon en conserve"),
    "لحم بقري": ("Beef", "Boeuf"),
    "بطاطا حلوة": ("Sweet potato", "Patate douce"),
    "موز": ("Banana", "Banane"),
    "لوز": ("Almonds", "Amandes"),
}


def populate_food_names(apps, schema_editor):
    Food = apps.get_model("core", "Food")
    for food in Food.objects.all():
        english, french = FOOD_NAMES.get(food.name, (food.name, food.name))
        food.name_en = english
        food.name_fr = french
        food.save(update_fields=["name_en", "name_fr"])


class Migration(migrations.Migration):
    dependencies = [("core", "0009_complete_legacy_exercise_translations")]
    operations = [
        migrations.AddField(model_name="food", name="name_en", field=models.CharField(blank=True, max_length=120)),
        migrations.AddField(model_name="food", name="name_fr", field=models.CharField(blank=True, max_length=120)),
        migrations.RunPython(populate_food_names, migrations.RunPython.noop),
    ]
