"""Structured starter content for the exercise library and complete programs."""

from .models import Exercise, TrainingProgram


IMAGES = {
    "chest": "https://images.unsplash.com/photo-1581009137042-c552e485697a?auto=format&fit=crop&w=900&q=85",
    "back": "https://images.unsplash.com/photo-1599058917765-a780eda07a3e?auto=format&fit=crop&w=900&q=85",
    "legs": "https://images.unsplash.com/photo-1434682881908-b43d0467b798?auto=format&fit=crop&w=900&q=85",
    "shoulders": "https://images.unsplash.com/photo-1532029837206-abbe2b7620e3?auto=format&fit=crop&w=900&q=85",
    "arms": "https://images.unsplash.com/photo-1581009146145-b5ef050c2e1e?auto=format&fit=crop&w=900&q=85",
    "core": "https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?auto=format&fit=crop&w=900&q=85",
    "cardio": "https://images.unsplash.com/photo-1538805060514-97d9cc17730c?auto=format&fit=crop&w=900&q=85",
    "home": "https://images.unsplash.com/photo-1598289431512-b97b0917affc?auto=format&fit=crop&w=900&q=85",
}


def exercise(name, ar, fr, muscles, muscles_ar, muscles_fr, equipment, image, instructions, mistakes):
    return {
        "name": name,
        "name_ar": ar,
        "name_fr": fr,
        "target_muscles_en": muscles,
        "target_muscles": muscles_ar,
        "target_muscles_fr": muscles_fr,
        "secondary_muscles": "Core and stabilizers",
        "secondary_muscles_en": "Core and stabilizers",
        "secondary_muscles_fr": "Tronc et stabilisateurs",
        "equipment": equipment,
        "difficulty": "متوسط",
        "instructions": instructions[0],
        "instructions_en": instructions[1],
        "instructions_fr": instructions[2],
        "common_mistakes": mistakes[0],
        "common_mistakes_en": mistakes[1],
        "common_mistakes_fr": mistakes[2],
        "image_url": IMAGES[image],
    }


EXERCISES = [
    exercise("Bench Press", "ضغط الصدر بالبار", "Developpe couche", "Chest", "الصدر", "Pectoraux", "Barbell", "chest",
             ("ثبّت القدمين ولوحي الكتف، أنزل البار إلى منتصف الصدر ثم ادفعه بثبات.", "Plant your feet and shoulder blades, lower to mid-chest, then press smoothly.", "Fixez les pieds et les omoplates, descendez vers le milieu de la poitrine puis poussez."),
             ("رفع الحوض أو فتح المرفقين كثيرًا.", "Lifting the hips or flaring the elbows.", "Decoller les hanches ou trop ecarter les coudes.")),
    exercise("Incline Dumbbell Press", "ضغط صدر مائل بالدمبل", "Developpe incline halteres", "Upper chest", "أعلى الصدر", "Haut des pectoraux", "Dumbbells", "chest",
             ("اضبط المقعد على 30 درجة، أنزل الدمبل بمحاذاة الصدر وادفع دون تصادم.", "Set the bench near 30 degrees, lower beside the chest and press without clanking.", "Reglez le banc a 30 degres, descendez pres de la poitrine puis poussez sans heurter."),
             ("زاوية عالية جدًا أو تقويس أسفل الظهر.", "Bench too steep or excessive lower-back arch.", "Banc trop incline ou cambrure excessive.")),
    exercise("Cable Fly", "تفتيح الصدر بالكابل", "Ecartes a la poulie", "Chest", "الصدر", "Pectoraux", "Cable", "chest",
             ("اثن المرفق قليلًا واجمع اليدين أمام الصدر مع عصر العضلة.", "Keep a soft elbow bend and bring the hands together while squeezing the chest.", "Gardez les coudes legerement flechis et rapprochez les mains en contractant."),
             ("تحويل الحركة إلى ضغط أو مد الذراع أكثر من اللازم.", "Turning it into a press or over-stretching.", "Transformer le mouvement en developpe ou trop etirer.")),
    exercise("Push-Up", "تمرين الضغط", "Pompes", "Chest", "الصدر", "Pectoraux", "Bodyweight", "home",
             ("اجعل الجسم خطًا واحدًا وانزل بالصدر بين اليدين ثم ادفع الأرض.", "Keep one straight line, lower the chest between the hands, then push the floor away.", "Gardez le corps aligne, descendez la poitrine entre les mains puis poussez le sol."),
             ("هبوط الحوض أو قصر مدى الحركة.", "Sagging hips or a shortened range.", "Hanches affaissees ou amplitude trop courte.")),
    exercise("Back Squat", "القرفصاء بالبار", "Squat barre", "Quadriceps and glutes", "الفخذ والأرداف", "Quadriceps et fessiers", "Barbell", "legs",
             ("ثبّت القدم كاملة، ادفع الركبتين مع اتجاه الأصابع وانزل بتحكم.", "Keep the whole foot planted, track knees over toes and descend under control.", "Gardez tout le pied au sol, alignez les genoux avec les orteils et descendez controle."),
             ("انهيار الركبتين للداخل أو رفع الكعب.", "Knees collapsing inward or heels lifting.", "Genoux vers l'interieur ou talons qui se levent.")),
    exercise("Leg Press", "ضغط الأرجل بالجهاز", "Presse a cuisses", "Quadriceps", "الفخذ الأمامي", "Quadriceps", "Machine", "legs",
             ("ضع القدمين بعرض الكتفين وانزل المنصة حتى مدى مريح دون رفع الحوض.", "Use a shoulder-width stance and lower to a comfortable depth without curling the hips.", "Placez les pieds largeur epaules et descendez sans decoller le bassin."),
             ("قفل الركبتين أو نزول أعمق من مرونة الحوض.", "Locking the knees or going deeper than hip mobility allows.", "Verrouiller les genoux ou descendre au-dela de la mobilite.")),
    exercise("Romanian Deadlift", "الرفعة الرومانية", "Souleve de terre roumain", "Hamstrings", "الفخذ الخلفي", "Ischio-jambiers", "Barbell", "legs",
             ("ادفع الورك للخلف مع ظهر محايد والبار قريبًا من الساقين.", "Push the hips back with a neutral spine and keep the bar close to the legs.", "Repoussez les hanches, gardez le dos neutre et la barre proche des jambes."),
             ("تحويلها إلى سكوات أو تقويس الظهر.", "Turning it into a squat or rounding the back.", "Transformer en squat ou arrondir le dos.")),
    exercise("Leg Extension", "تمديد الأرجل", "Extension des jambes", "Quadriceps", "الفخذ الأمامي", "Quadriceps", "Machine", "legs",
             ("حاذِ الركبة مع محور الجهاز وارفع بتحكم مع توقف قصير بالأعلى.", "Align the knee with the machine pivot and lift under control with a brief squeeze.", "Alignez le genou avec l'axe et montez controle avec une courte contraction."),
             ("الركل بسرعة أو رفع الحوض عن المقعد.", "Kicking fast or lifting the hips from the seat.", "Donner un coup rapide ou decoller le bassin.")),
    exercise("Seated Leg Curl", "ثني الأرجل جالسًا", "Leg curl assis", "Hamstrings", "الفخذ الخلفي", "Ischio-jambiers", "Machine", "legs",
             ("ثبّت الفخذين واسحب الوسادة لأسفل حتى انقباض كامل.", "Pin the thighs down and curl the pad through a full controlled contraction.", "Bloquez les cuisses et ramenez le coussin avec une contraction complete."),
             ("رفع الورك أو ترك الوزن يسقط.", "Hips lifting or letting the stack drop.", "Lever les hanches ou laisser tomber la charge.")),
    exercise("Standing Calf Raise", "رفع السمانة واقفًا", "Mollets debout", "Calves", "السمانة", "Mollets", "Machine", "legs",
             ("انزل بالكعب لتمدد واضح ثم اصعد على رؤوس الأصابع دون ارتداد.", "Lower into a full stretch, then rise onto the toes without bouncing.", "Descendez en etirement complet puis montez sur les pointes sans rebond."),
             ("التكرارات السريعة أو مدى قصير.", "Bouncing reps or a short range.", "Repetitions rapides ou amplitude courte.")),
    exercise("Conventional Deadlift", "الرفعة الميتة", "Souleve de terre", "Posterior chain", "السلسلة الخلفية", "Chaine posterieure", "Barbell", "back",
             ("قرّب البار من الساق، شد الجذع وادفع الأرض حتى الوقوف.", "Keep the bar close, brace hard and push the floor away until standing.", "Gardez la barre proche, gainez fort et poussez le sol jusqu'a la station debout."),
             ("سحب البار بظهر مقوس أو فرط مد الظهر بالأعلى.", "Pulling with a rounded back or overextending at lockout.", "Tirer dos rond ou hyperetendre en haut.")),
    exercise("Lat Pulldown", "السحب العلوي", "Tirage vertical", "Lats", "الظهر العريض", "Grand dorsal", "Cable", "back",
             ("ارفع الصدر واسحب المرفقين نحو الجانبين حتى أعلى الصدر.", "Lift the chest and drive the elbows down until the bar reaches the upper chest.", "Sortez la poitrine et tirez les coudes vers le bas jusqu'au haut du torse."),
             ("التأرجح للخلف أو السحب خلف الرقبة.", "Swinging backward or pulling behind the neck.", "Se balancer ou tirer derriere la nuque.")),
    exercise("Barbell Row", "التجديف بالبار", "Rowing barre", "Mid back", "منتصف الظهر", "Milieu du dos", "Barbell", "back",
             ("ثبّت الجذع مائلًا واسحب البار نحو أسفل الضلوع بالمرفقين.", "Hold a stable hip hinge and row the bar toward the lower ribs.", "Gardez le buste incline stable et tirez la barre vers les cotes basses."),
             ("تحريك الجذع مع كل تكرار أو تقويس الرقبة.", "Jerking the torso or craning the neck.", "Balancer le torse ou casser la nuque.")),
    exercise("Seated Cable Row", "التجديف بالكابل جالسًا", "Rowing poulie basse", "Mid back", "منتصف الظهر", "Milieu du dos", "Cable", "back",
             ("ابقَ طويلًا واسحب المقبض نحو السرة مع جمع لوحي الكتف.", "Sit tall and pull toward the navel while drawing the shoulder blades together.", "Restez droit et tirez vers le nombril en rapprochant les omoplates."),
             ("الانحناء المفرط للأمام والخلف.", "Excessive rocking forward and backward.", "Balancement excessif avant-arriere.")),
    exercise("Pull-Up", "العقلة", "Tractions", "Lats", "الظهر العريض", "Grand dorsal", "Bodyweight", "back",
             ("ابدأ بكتفين نشيطين واسحب الصدر نحو العارضة دون ركل.", "Start with active shoulders and pull the chest toward the bar without kicking.", "Activez les epaules et tirez la poitrine vers la barre sans elan."),
             ("التأرجح أو عدم مد الذراع في الأسفل.", "Swinging or skipping full extension.", "Se balancer ou eviter l'extension complete.")),
    exercise("Dumbbell Shoulder Press", "ضغط الكتف بالدمبل", "Developpe epaules halteres", "Shoulders", "الأكتاف", "Epaules", "Dumbbells", "shoulders",
             ("شد الجذع وادفع الدمبل فوق الكتفين في مسار ثابت.", "Brace the core and press the dumbbells over the shoulders on a stable path.", "Gainez et poussez les halteres au-dessus des epaules sur une trajectoire stable."),
             ("تقويس الظهر أو نزول المرفقين خلف الجسم.", "Arching the back or dropping elbows behind the body.", "Cambrer le dos ou placer les coudes trop en arriere.")),
    exercise("Lateral Raise", "الرفع الجانبي", "Elevations laterales", "Side delts", "الكتف الجانبي", "Deltoides lateraux", "Dumbbells", "shoulders",
             ("ارفع المرفقين جانبًا حتى مستوى الكتف بوزن يمكنك التحكم به.", "Lead with the elbows to shoulder height using a controllable load.", "Montez les coudes jusqu'aux epaules avec une charge controlee."),
             ("التأرجح أو رفع الكتفين نحو الأذنين.", "Swinging or shrugging the shoulders.", "Se balancer ou hausser les epaules.")),
    exercise("Face Pull", "سحب الحبل للوجه", "Face pull", "Rear delts", "الكتف الخلفي", "Deltoides posterieurs", "Cable", "shoulders",
             ("اسحب الحبل نحو العينين وافتح اليدين مع دوران خارجي.", "Pull the rope toward eye level and separate the hands with external rotation.", "Tirez la corde vers les yeux et ecartez les mains en rotation externe."),
             ("وزن كبير يجعل أسفل الظهر يتقوس.", "Too much load causing the lower back to arch.", "Charge trop lourde qui cambre le bas du dos.")),
    exercise("Dumbbell Curl", "ثني البايسبس بالدمبل", "Curl halteres", "Biceps", "البايسبس", "Biceps", "Dumbbells", "arms",
             ("ثبّت المرفقين بجانب الجسم وارفع بتحكم ثم انزل كاملًا.", "Keep elbows by the sides, curl under control and lower fully.", "Gardez les coudes pres du corps, montez controle puis descendez completement."),
             ("التأرجح أو تقديم المرفقين للأمام.", "Swinging or drifting the elbows forward.", "Se balancer ou avancer les coudes.")),
    exercise("Hammer Curl", "ثني المطرقة", "Curl marteau", "Biceps and forearms", "البايسبس والساعد", "Biceps et avant-bras", "Dumbbells", "arms",
             ("أبقِ راحتي اليد متقابلتين وارفع دون تحريك الكتف.", "Keep palms facing each other and curl without moving the shoulder.", "Gardez les paumes face a face et montez sans bouger l'epaule."),
             ("إمالة الجسم أو قصر النزول.", "Leaning the body or shortening the lowering phase.", "Incliner le corps ou raccourcir la descente.")),
    exercise("Triceps Pushdown", "دفع الترايسبس بالكابل", "Extension triceps poulie", "Triceps", "الترايسبس", "Triceps", "Cable", "arms",
             ("ثبّت المرفقين ومد الساعدين للأسفل حتى الاستقامة.", "Pin the elbows and extend the forearms down to a full lockout.", "Fixez les coudes et tendez les avant-bras jusqu'a l'extension complete."),
             ("تحريك الكتفين أو فتح المرفقين.", "Moving the shoulders or flaring the elbows.", "Bouger les epaules ou ecarter les coudes.")),
    exercise("Overhead Triceps Extension", "تمديد الترايسبس فوق الرأس", "Extension triceps au-dessus", "Triceps", "الترايسبس", "Triceps", "Dumbbell", "arms",
             ("ثبّت الجذع والمرفقين، أنزل الوزن خلف الرأس ثم مد الذراعين.", "Brace and keep elbows fixed, lower behind the head, then extend.", "Gainez, fixez les coudes, descendez derriere la tete puis tendez."),
             ("فتح المرفقين أو تقويس الظهر.", "Elbows flaring or back arching.", "Ecarter les coudes ou cambrer le dos.")),
    exercise("Hip Thrust", "دفع الورك", "Hip thrust", "Glutes", "الأرداف", "Fessiers", "Barbell", "legs",
             ("ثبّت أعلى الظهر على المقعد وادفع الورك حتى يصبح الجذع موازيًا للأرض.", "Anchor the upper back and drive the hips until the torso is parallel to the floor.", "Fixez le haut du dos et poussez les hanches jusqu'a aligner le tronc."),
             ("فرط مد أسفل الظهر بدل عصر الأرداف.", "Overextending the lower back instead of squeezing the glutes.", "Hyperetendre le dos au lieu de contracter les fessiers.")),
    exercise("Cable Glute Kickback", "ركل الأرداف بالكابل", "Extension hanche poulie", "Glutes", "الأرداف", "Fessiers", "Cable", "legs",
             ("ثبّت الحوض ومد الساق للخلف من مفصل الورك دون دوران.", "Keep the pelvis square and extend from the hip without rotating.", "Gardez le bassin fixe et tendez la hanche sans rotation."),
             ("تقويس الظهر أو فتح الحوض.", "Arching the back or opening the pelvis.", "Cambrer le dos ou ouvrir le bassin.")),
    exercise("Plank", "البلانك", "Planche", "Core", "البطن والجذع", "Sangle abdominale", "Bodyweight", "core",
             ("شد البطن والأرداف وحافظ على خط مستقيم من الرأس للكعب.", "Brace the abs and glutes, keeping a straight line from head to heels.", "Contractez abdos et fessiers en gardant une ligne droite tete-talons."),
             ("هبوط الحوض أو حبس النفس.", "Sagging hips or holding the breath.", "Hanches basses ou respiration bloquee.")),
    exercise("Cable Crunch", "كرنش بالكابل", "Crunch a la poulie", "Abs", "عضلات البطن", "Abdominaux", "Cable", "core",
             ("قرّب الضلوع من الحوض بثني الجذع مع ثبات الورك.", "Bring ribs toward pelvis by flexing the trunk while the hips stay fixed.", "Rapprochez les cotes du bassin en flechissant le tronc, hanches fixes."),
             ("السحب بالذراعين أو الجلوس على الكعب.", "Pulling with the arms or sitting onto the heels.", "Tirer avec les bras ou s'asseoir sur les talons.")),
    exercise("Hanging Knee Raise", "رفع الركبتين معلقًا", "Releve de genoux suspendu", "Lower abs", "أسفل البطن", "Bas des abdominaux", "Bodyweight", "core",
             ("لف الحوض للأعلى وارفع الركبتين دون تأرجح.", "Curl the pelvis upward and raise the knees without swinging.", "Enroulez le bassin et montez les genoux sans balancement."),
             ("استخدام الزخم أو الاكتفاء بثني الورك.", "Using momentum or only flexing at the hips.", "Utiliser l'elan ou seulement flechir les hanches.")),
    exercise("Treadmill Run", "الجري على السير", "Course sur tapis", "Cardio", "القلب والتحمل", "Cardio", "Treadmill", "cardio",
             ("ابدأ بخمس دقائق هادئة، ارفع السرعة تدريجيًا وحافظ على خطوة طبيعية.", "Warm up for five minutes, increase speed gradually and keep a natural stride.", "Echauffez-vous cinq minutes, augmentez progressivement et gardez une foulee naturelle."),
             ("التمسك بالمقابض أو زيادة السرعة فجأة.", "Holding the rails or jumping speed too quickly.", "S'accrocher aux poignees ou accelerer brutalement.")),
    exercise("Stationary Bike", "الدراجة الثابتة", "Velo stationnaire", "Cardio and legs", "القلب والأرجل", "Cardio et jambes", "Bike", "cardio",
             ("اضبط المقعد بحيث تبقى الركبة مثنية قليلًا في أسفل الدواسة.", "Set the seat so the knee stays slightly bent at the bottom of the pedal stroke.", "Reglez la selle pour garder le genou legerement flechi en bas."),
             ("مقعد منخفض جدًا أو مقاومة تمنع إيقاعًا سلسًا.", "Seat too low or resistance that ruins a smooth cadence.", "Selle trop basse ou resistance qui casse la cadence.")),
    exercise("Burpee", "البيربي", "Burpee", "Full body", "الجسم كامل", "Corps entier", "Bodyweight", "home",
             ("انزل لوضع الضغط، ثبّت الجذع، أعد القدمين ثم اقفز بهدوء.", "Move to a plank with control, brace, return the feet and jump softly.", "Passez en planche controlee, gainez, ramenez les pieds puis sautez souplement."),
             ("تقويس الظهر في البلانك أو هبوط قاسٍ.", "Arching in the plank or landing hard.", "Cambrer en planche ou atterrir lourdement.")),
]


MEAL_PLAN = [
    {"type": "breakfast", "name_ar": "شوفان بالحليب والموز", "name_en": "Oats with milk and banana", "name_fr": "Avoine, lait et banane", "portion": "80 g + 250 ml + 1", "calories": 560, "protein": 25},
    {"type": "snack", "name_ar": "زبادي يوناني ولوز", "name_en": "Greek yogurt and almonds", "name_fr": "Yaourt grec et amandes", "portion": "200 g + 20 g", "calories": 260, "protein": 23},
    {"type": "lunch", "name_ar": "دجاج وأرز وخضار", "name_en": "Chicken, rice and vegetables", "name_fr": "Poulet, riz et legumes", "portion": "180 g + 220 g + 200 g", "calories": 690, "protein": 55},
    {"type": "pre_workout", "name_ar": "موز وقهوة وماء", "name_en": "Banana, coffee and water", "name_fr": "Banane, cafe et eau", "portion": "1 + 1 cup + 500 ml", "calories": 110, "protein": 1},
    {"type": "dinner", "name_ar": "سمك وبطاطا وسلطة", "name_en": "Fish, potatoes and salad", "name_fr": "Poisson, pommes de terre et salade", "portion": "180 g + 300 g + 1 bowl", "calories": 620, "protein": 48},
]


BEGINNER_SCHEDULE = [
    {"day": 1, "title_ar": "علوي A", "title_en": "Upper A", "title_fr": "Haut A", "focus_ar": "الصدر والظهر والذراع", "focus_en": "Chest, back and arms", "focus_fr": "Pectoraux, dos et bras", "exercises": [("Bench Press", 3, "8-10", 120), ("Lat Pulldown", 3, "10-12", 90), ("Dumbbell Shoulder Press", 3, "8-10", 90), ("Dumbbell Curl", 2, "12", 60), ("Triceps Pushdown", 2, "12", 60)]},
    {"day": 2, "title_ar": "سفلي A", "title_en": "Lower A", "title_fr": "Bas A", "focus_ar": "الفخذ والأرداف والبطن", "focus_en": "Legs, glutes and core", "focus_fr": "Jambes, fessiers et abdos", "exercises": [("Back Squat", 3, "8-10", 120), ("Romanian Deadlift", 3, "10", 120), ("Leg Extension", 2, "12", 60), ("Standing Calf Raise", 3, "15", 60), ("Plank", 3, "30-45 sec", 45)]},
    {"day": 3, "title_ar": "راحة نشطة", "title_en": "Active recovery", "title_fr": "Recuperation active", "focus_ar": "مشي وتمدد 30 دقيقة", "focus_en": "Walk and mobility for 30 minutes", "focus_fr": "Marche et mobilite 30 minutes", "exercises": []},
    {"day": 4, "title_ar": "علوي B", "title_en": "Upper B", "title_fr": "Haut B", "focus_ar": "الظهر والصدر والأكتاف", "focus_en": "Back, chest and shoulders", "focus_fr": "Dos, pectoraux et epaules", "exercises": [("Incline Dumbbell Press", 3, "10", 90), ("Seated Cable Row", 3, "10", 90), ("Lateral Raise", 3, "15", 60), ("Hammer Curl", 2, "12", 60), ("Overhead Triceps Extension", 2, "12", 60)]},
    {"day": 5, "title_ar": "سفلي B", "title_en": "Lower B", "title_fr": "Bas B", "focus_ar": "الأرجل والأرداف", "focus_en": "Legs and glutes", "focus_fr": "Jambes et fessiers", "exercises": [("Leg Press", 3, "10", 120), ("Hip Thrust", 3, "10", 90), ("Seated Leg Curl", 3, "12", 60), ("Cable Glute Kickback", 2, "15", 60), ("Cable Crunch", 3, "12", 60)]},
    {"day": 6, "title_ar": "كارديو اختياري", "title_en": "Optional cardio", "title_fr": "Cardio optionnel", "focus_ar": "شدة خفيفة إلى متوسطة", "focus_en": "Easy to moderate intensity", "focus_fr": "Intensite faible a moderee", "exercises": [("Stationary Bike", 1, "25 min", 0)]},
    {"day": 7, "title_ar": "راحة", "title_en": "Rest", "title_fr": "Repos", "focus_ar": "نوم جيد وتحضير الوجبات", "focus_en": "Sleep well and prepare meals", "focus_fr": "Bien dormir et preparer les repas", "exercises": []},
]

ADVANCED_SCHEDULE = [
    {"day": 1, "title_ar": "دفع", "title_en": "Push", "title_fr": "Poussee", "focus_ar": "الصدر والكتف والترايسبس", "focus_en": "Chest, shoulders and triceps", "focus_fr": "Pectoraux, epaules et triceps", "exercises": [("Bench Press", 4, "5-8", 150), ("Incline Dumbbell Press", 4, "8-10", 90), ("Cable Fly", 3, "12-15", 60), ("Lateral Raise", 4, "12-15", 60), ("Triceps Pushdown", 3, "10-12", 60)]},
    {"day": 2, "title_ar": "سحب", "title_en": "Pull", "title_fr": "Tirage", "focus_ar": "الظهر والبايسبس", "focus_en": "Back and biceps", "focus_fr": "Dos et biceps", "exercises": [("Conventional Deadlift", 3, "4-6", 180), ("Pull-Up", 4, "6-10", 120), ("Barbell Row", 4, "8-10", 120), ("Face Pull", 3, "15", 60), ("Dumbbell Curl", 3, "10-12", 60)]},
    {"day": 3, "title_ar": "أرجل", "title_en": "Legs", "title_fr": "Jambes", "focus_ar": "قوة وحجم الأرجل", "focus_en": "Leg strength and size", "focus_fr": "Force et volume des jambes", "exercises": [("Back Squat", 4, "5-8", 180), ("Romanian Deadlift", 4, "8", 150), ("Leg Press", 3, "10", 120), ("Seated Leg Curl", 3, "12", 60), ("Standing Calf Raise", 4, "15", 60)]},
    {"day": 4, "title_ar": "راحة", "title_en": "Rest", "title_fr": "Repos", "focus_ar": "تعافٍ ومشي خفيف", "focus_en": "Recovery and easy walking", "focus_fr": "Recuperation et marche douce", "exercises": []},
    {"day": 5, "title_ar": "علوي ثقيل", "title_en": "Heavy upper", "title_fr": "Haut lourd", "focus_ar": "تقدم تدريجي في الأوزان", "focus_en": "Progressive overload", "focus_fr": "Surcharge progressive", "exercises": [("Incline Dumbbell Press", 4, "6-8", 120), ("Lat Pulldown", 4, "8", 120), ("Dumbbell Shoulder Press", 3, "8", 90), ("Seated Cable Row", 3, "10", 90), ("Hammer Curl", 3, "10", 60)]},
    {"day": 6, "title_ar": "سفلي وحجم", "title_en": "Lower volume", "title_fr": "Bas volume", "focus_ar": "الأرداف والفخذ", "focus_en": "Glutes and legs", "focus_fr": "Fessiers et jambes", "exercises": [("Hip Thrust", 4, "8-10", 120), ("Leg Press", 4, "12", 90), ("Leg Extension", 3, "15", 60), ("Seated Leg Curl", 3, "15", 60), ("Hanging Knee Raise", 3, "12", 60)]},
    {"day": 7, "title_ar": "راحة", "title_en": "Rest", "title_fr": "Repos", "focus_ar": "تعافٍ كامل", "focus_en": "Full recovery", "focus_fr": "Recuperation complete", "exercises": []},
]

HOME_SCHEDULE = [
    {"day": 1, "title_ar": "جسم كامل A", "title_en": "Full body A", "title_fr": "Corps entier A", "focus_ar": "قوة أساسية", "focus_en": "Base strength", "focus_fr": "Force de base", "exercises": [("Push-Up", 4, "8-15", 60), ("Back Squat", 4, "12-15", 60), ("Plank", 3, "30-45 sec", 45), ("Burpee", 3, "8", 60)]},
    {"day": 2, "title_ar": "مشي وتعافٍ", "title_en": "Walk and recover", "title_fr": "Marche et recuperation", "focus_ar": "30 دقيقة مشي", "focus_en": "30-minute walk", "focus_fr": "Marche de 30 minutes", "exercises": []},
    {"day": 3, "title_ar": "جسم كامل B", "title_en": "Full body B", "title_fr": "Corps entier B", "focus_ar": "الأرجل والجذع", "focus_en": "Legs and core", "focus_fr": "Jambes et abdos", "exercises": [("Romanian Deadlift", 4, "12", 60), ("Push-Up", 4, "8-15", 60), ("Hanging Knee Raise", 3, "10", 45), ("Burpee", 3, "10", 60)]},
    {"day": 4, "title_ar": "راحة", "title_en": "Rest", "title_fr": "Repos", "focus_ar": "تمدد ونوم", "focus_en": "Mobility and sleep", "focus_fr": "Mobilite et sommeil", "exercises": []},
    {"day": 5, "title_ar": "لياقة كاملة", "title_en": "Conditioning", "title_fr": "Conditionnement", "focus_ar": "دائرة تدريبية 4 جولات", "focus_en": "Four-round circuit", "focus_fr": "Circuit de quatre tours", "exercises": [("Back Squat", 4, "15", 45), ("Push-Up", 4, "12", 45), ("Burpee", 4, "8", 45), ("Plank", 4, "30 sec", 30)]},
    {"day": 6, "title_ar": "نشاط اختياري", "title_en": "Optional activity", "title_fr": "Activite optionnelle", "focus_ar": "دراجة أو مشي", "focus_en": "Bike or walk", "focus_fr": "Velo ou marche", "exercises": [("Stationary Bike", 1, "25 min", 0)]},
    {"day": 7, "title_ar": "راحة", "title_en": "Rest", "title_fr": "Repos", "focus_ar": "تحضير الأسبوع", "focus_en": "Prepare the week", "focus_fr": "Preparer la semaine", "exercises": []},
]


PROGRAMS = [
    {"name": "برنامج مبتدئ 4 أيام", "name_en": "Beginner 4-day plan", "name_fr": "Programme debutant 4 jours", "goal": "بناء عضلات وخسارة دهون", "goal_en": "Build muscle and lose fat", "goal_fr": "Muscle et perte de graisse", "level": "beginner", "location": "gym", "days_per_week": 4, "description": "خطة Upper/Lower متوازنة مع تقدم أسبوعي بسيط.", "description_en": "A balanced upper/lower plan with simple weekly progression.", "description_fr": "Programme haut/bas equilibre avec progression hebdomadaire.", "weekly_schedule": BEGINNER_SCHEDULE, "daily_water_ml": 2500, "image_url": IMAGES["chest"], "is_featured": True},
    {"name": "برنامج تضخيم 5 أيام", "name_en": "Advanced 5-day hypertrophy", "name_fr": "Hypertrophie avancee 5 jours", "goal": "زيادة الكتلة العضلية", "goal_en": "Gain muscle mass", "goal_fr": "Prise de masse musculaire", "level": "advanced", "location": "gym", "days_per_week": 5, "description": "حجم تدريبي أعلى مع أيام دفع وسحب وأرجل.", "description_en": "Higher training volume with push, pull and leg days.", "description_fr": "Volume eleve avec jours poussee, tirage et jambes.", "weekly_schedule": ADVANCED_SCHEDULE, "daily_water_ml": 3000, "image_url": IMAGES["back"], "is_featured": True},
    {"name": "برنامج المنزل 3 أيام", "name_en": "Home 3-day plan", "name_fr": "Programme maison 3 jours", "goal": "لياقة عامة وخسارة دهون", "goal_en": "General fitness and fat loss", "goal_fr": "Forme generale et perte de graisse", "level": "beginner", "location": "home", "days_per_week": 3, "description": "برنامج كامل بوزن الجسم ومعدات بسيطة.", "description_en": "A complete bodyweight and minimal-equipment plan.", "description_fr": "Programme complet au poids du corps avec peu de materiel.", "weekly_schedule": HOME_SCHEDULE, "daily_water_ml": 2400, "image_url": IMAGES["home"], "is_featured": True},
]


def seed_fitness_content():
    exercises_by_name = {}
    for item in EXERCISES:
        name = item["name"]
        defaults = {key: value for key, value in item.items() if key != "name"}
        obj, _ = Exercise.objects.update_or_create(name=name, defaults=defaults)
        exercises_by_name[name] = obj

    for item in PROGRAMS:
        name = item["name"]
        defaults = {key: value for key, value in item.items() if key != "name"}
        defaults["meal_plan"] = MEAL_PLAN
        program, _ = TrainingProgram.objects.update_or_create(name=name, defaults=defaults)
        exercise_names = {
            row[0]
            for day in item["weekly_schedule"]
            for row in day.get("exercises", [])
        }
        program.exercises.set(
            [exercises_by_name[exercise_name] for exercise_name in exercise_names if exercise_name in exercises_by_name]
        )
