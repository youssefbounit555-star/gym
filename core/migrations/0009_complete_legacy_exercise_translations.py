from django.db import migrations


TRANSLATIONS = {
    "Squat": {
        "name_ar": "القرفصاء بالبار",
        "name_fr": "Squat barre",
        "target_muscles_en": "Legs",
        "target_muscles_fr": "Jambes",
        "instructions_en": "Keep your back stable and descend until your thighs are close to parallel.",
        "instructions_fr": "Gardez le dos stable et descendez jusqu'a ce que les cuisses soient presque paralleles.",
        "common_mistakes_en": "Letting the knees cave in or losing foot balance.",
        "common_mistakes_fr": "Laisser les genoux rentrer ou perdre l'equilibre des pieds.",
    },
    "Shoulder Press": {
        "name_ar": "ضغط الكتفين بالدمبل",
        "name_fr": "Developpe epaules halteres",
        "target_muscles_en": "Shoulders",
        "target_muscles_fr": "Epaules",
        "instructions_en": "Press upward without excessively arching your lower back.",
        "instructions_fr": "Poussez vers le haut sans cambrer excessivement le bas du dos.",
        "common_mistakes_en": "Using more weight than you can control or forcefully locking the elbows.",
        "common_mistakes_fr": "Utiliser une charge non maitrisee ou verrouiller brutalement les coudes.",
    },
}


def complete_translations(apps, schema_editor):
    Exercise = apps.get_model("core", "Exercise")
    for name, values in TRANSLATIONS.items():
        Exercise.objects.filter(name=name).update(**values)


class Migration(migrations.Migration):
    dependencies = [("core", "0008_trainingprogram_reminders_workoutplanevent")]
    operations = [migrations.RunPython(complete_translations, migrations.RunPython.noop)]
