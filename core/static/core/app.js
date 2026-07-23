if (window.lucide) {
  window.lucide.createIcons();
}

const sidebar = document.querySelector("[data-sidebar]");
const menuButton = document.querySelector("[data-menu]");

menuButton?.addEventListener("click", () => {
  sidebar?.classList.toggle("open");
});

document.addEventListener("click", (event) => {
  if (!sidebar || !menuButton) return;
  const clickedInside = sidebar.contains(event.target) || menuButton.contains(event.target);
  if (!clickedInside) sidebar.classList.remove("open");
});

document.querySelectorAll(".side-nav a").forEach((link) => {
  link.addEventListener("click", () => sidebar?.classList.remove("open"));
});

const translations = {
  nav_dashboard: ["الرئيسية", "Dashboard", "Tableau de bord"],
  nav_profile: ["الملف الشخصي", "Profile", "Profil"],
  nav_nutrition: ["التغذية", "Nutrition", "Nutrition"],
  nav_exercises: ["مكتبة التمارين", "Exercise library", "Bibliotheque d'exercices"],
  nav_programs: ["برنامجي", "My plan", "Mon programme"],
  nav_weights: ["تتبع الأوزان", "Weight tracker", "Suivi des charges"],
  nav_body_scan: ["مسح الجسم", "Body scan", "Scan corporel"],
  nav_progress: ["تقدم الجسم", "Body progress", "Progression du corps"],
  nav_records: ["الأرقام الشخصية", "Personal records", "Records personnels"],
  nav_health: ["صحتي", "My health", "Ma sante"],
  nav_calendar: ["التقويم", "Calendar", "Calendrier"],
  nav_achievements: ["الإنجازات", "Achievements", "Reussites"],
  nav_community: ["المجتمع", "Community", "Communaute"],
  nav_today: ["اليوم", "Today", "Aujourd'hui"],
  nav_plan: ["الخطة", "Plan", "Programme"],
  nav_record: ["تسجيل", "Log", "Saisie"],
  nav_me: ["حسابي", "Account", "Compte"],
  nav_coach: ["المدرب", "Coach", "Coach"],
  tab_home: ["الرئيسية", "Home", "Accueil"],
  tab_food: ["الغذاء", "Food", "Repas"],
  tab_plan: ["البرنامج", "Plan", "Programme"],
  tab_weights: ["الأوزان", "Weights", "Charges"],
  tab_me: ["حسابي", "Me", "Moi"],
  tab_today: ["اليوم", "Today", "Aujourd'hui"],
  tab_record: ["تسجيل", "Log", "Saisie"],
  tab_community: ["المجتمع", "Community", "Communaute"],
  today_title: ["اليوم", "Today", "Aujourd'hui"],
  readiness: ["الجاهزية", "Readiness", "Etat de forme"],
  readiness_pending: ["الجاهزية غير مسجلة", "Readiness not logged", "Etat de forme non renseigne"],
  recovery_day: ["اليوم للاستشفاء والحركة الخفيفة", "Recovery and light movement today", "Recuperation et mobilite legere aujourd'hui"],
  exercises_count: ["تمارين", "exercises", "exercices"],
  continue_workout: ["تابع تمرينك", "Resume workout", "Reprendre la seance"],
  session_in_progress: ["لديك حصة قيد التنفيذ", "You have a workout in progress", "Une seance est en cours"],
  start_today_workout: ["ابدأ تمرين اليوم", "Start today's workout", "Commencer la seance du jour"],
  estimated_duration: ["المدة المتوقعة", "Estimated duration", "Duree estimee"],
  log_recovery: ["سجّل التعافي", "Log recovery", "Noter la recuperation"],
  water_remaining: ["الماء المتبقي", "Water remaining", "Eau restante"],
  next_meal: ["الوجبة التالية", "Next meal", "Prochain repas"],
  protein_left: ["بروتين متبقٍ", "protein remaining", "proteines restantes"],
  recovery_status: ["النوم والاستشفاء", "Sleep and recovery", "Sommeil et recuperation"],
  quality: ["الجودة", "Quality", "Qualite"],
  log_sleep: ["سجّل نومك", "Log your sleep", "Noter votre sommeil"],
  today_goal: ["هدف اليوم", "Today's goal", "Objectif du jour"],
  keep_consistent: ["حافظ على الالتزام", "Stay consistent", "Restez regulier"],
  today_workout: ["تمرين اليوم", "Today's workout", "Seance du jour"],
  your_prescription: ["وصفتك التدريبية", "Your training prescription", "Votre prescription"],
  full_plan: ["الخطة كاملة", "Full plan", "Plan complet"],
  suggested_load: ["الوزن المقترح", "Suggested load", "Charge suggeree"],
  recovery_plan_title: ["خطة تعافٍ", "Recovery plan", "Plan de recuperation"],
  recovery_plan_text: ["20-30 دقيقة مشي هادئ، حركة للمفاصل، ماء كافٍ ونوم مبكر.", "20-30 minutes of easy walking, joint mobility, enough water and early sleep.", "20 a 30 minutes de marche, mobilite, hydratation et sommeil tot."],
  daily_checkin: ["فحص يومي", "Daily check-in", "Bilan quotidien"],
  how_ready: ["كيف تشعر اليوم؟", "How do you feel today?", "Comment vous sentez-vous aujourd'hui ?"],
  update_checkin: ["تحديث الفحص", "Update check-in", "Mettre a jour le bilan"],
  calculate_readiness: ["احسب جاهزيتي", "Calculate readiness", "Calculer mon etat de forme"],
  fitforge_coach: ["مدرب FitForge", "FitForge Coach", "Coach FitForge"],
  ask_your_data: ["اسأل بياناتك، لا التخمين", "Ask your data, not guesses", "Interrogez vos donnees, pas des suppositions"],
  coach_intro: ["أحلل تمارينك وغذاءك ونومك لأشرح ما يجب تغييره.", "I analyze your training, food and sleep to explain what to change.", "J'analyse vos seances, repas et sommeil pour expliquer quoi changer."],
  intensity_full: ["شدة كاملة", "Full intensity", "Intensite complete"],
  intensity_moderate: ["شدة متوسطة", "Moderate intensity", "Intensite moderee"],
  intensity_light: ["حصة خفيفة", "Light session", "Seance legere"],
  intensity_recovery: ["تعافٍ فقط", "Recovery only", "Recuperation uniquement"],
  readiness_recommendation_full: ["جاهز لحصة كاملة مع محاولة تقدم صغيرة ومدروسة.", "You are ready for a full session with a small, controlled progression.", "Vous etes pret pour une seance complete avec une petite progression maitrisee."],
  readiness_recommendation_moderate: ["نفّذ الحصة مع خفض مجموعة واحدة من التمارين المساعدة.", "Do the session with one fewer set on accessory exercises.", "Faites la seance avec une serie de moins sur les exercices accessoires."],
  readiness_recommendation_light: ["خفّض الحجم والوزن وابتعد عن التكرارات القريبة من الفشل.", "Reduce volume and load, and stay away from failure.", "Reduisez le volume et la charge, sans aller proche de l'echec."],
  readiness_recommendation_recovery: ["اليوم للتعافي والمشي والحركة الخفيفة، بلا حصة مقاومة ثقيلة.", "Use today for recovery, walking and light movement, with no heavy resistance session.", "Consacrez la journee a la recuperation, la marche et la mobilite legere."],
  sleep_hours: ["ساعات النوم", "Sleep hours", "Heures de sommeil"],
  sleep_quality: ["جودة النوم", "Sleep quality", "Qualite du sommeil"],
  fatigue: ["التعب", "Fatigue", "Fatigue"],
  soreness: ["إجهاد العضلات", "Muscle soreness", "Courbatures"],
  mood: ["المزاج", "Mood", "Humeur"],
  pain_areas: ["مكان الألم إن وجد", "Pain area, if any", "Zone douloureuse, le cas echeant"],
  coach_title: ["مدربك", "Your coach", "Votre coach"],
  data_coach_title: ["مدرب يفهم سجلك", "A coach that understands your history", "Un coach qui comprend votre historique"],
  data_coach_subtitle: ["الإجابات مبنية على تمارينك ووجباتك وقياساتك وجاهزيتك.", "Answers use your workouts, meals, measurements and readiness.", "Les reponses utilisent vos seances, repas, mesures et votre etat de forme."],
  private_data: ["بياناتك خاصة", "Your data is private", "Vos donnees sont privees"],
  coach_empty_title: ["ابدأ بسؤال حقيقي عن أدائك", "Start with a real question about your performance", "Commencez par une vraie question sur vos performances"],
  coach_empty_text: ["يمكنني مقارنة حجم التدريب، أفضل الأوزان، أهداف الغذاء ودرجة الاستشفاء.", "I can compare training volume, best loads, nutrition targets and recovery.", "Je peux comparer le volume, les meilleures charges, la nutrition et la recuperation."],
  coach_prompt_placeholder: ["اسأل عن أدائك، برنامجك، التغذية أو سبب توقف التقدم...", "Ask about performance, your plan, nutrition or stalled progress...", "Posez une question sur vos performances, votre plan ou votre nutrition..."],
  progress_story_title: ["قصة التقدم", "Progress story", "Histoire de progression"],
  progress_story: ["قصة التقدم", "Progress story", "Histoire de progression"],
  progress_story_heading: ["لا تراقب رقمًا واحدًا، اقرأ الاتجاه.", "Do not watch one number; read the trend.", "Ne suivez pas un seul chiffre, observez la tendance."],
  print_report: ["طباعة التقرير", "Print report", "Imprimer le rapport"],
  workouts_current_period: ["تمارين آخر 30 يومًا", "Workouts in the last 30 days", "Seances des 30 derniers jours"],
  volume_current_period: ["حجم التدريب", "Training volume", "Volume d'entrainement"],
  weight_change: ["تغير الوزن", "Weight change", "Variation du poids"],
  forecast: ["التوقع التقريبي", "Estimated forecast", "Prevision estimee"],
  weight_trend: ["اتجاه الوزن", "Weight trend", "Tendance du poids"],
  fat_trend: ["نسبة الدهون", "Body-fat trend", "Evolution de la masse grasse"],
  training_volume_trend: ["حجم التدريب", "Training volume", "Volume d'entrainement"],
  photo_comparison: ["مقارنة الصور", "Photo comparison", "Comparaison des photos"],
  same_pose: ["قبل وبعد بنفس المرجع", "Before and after with the same pose", "Avant et apres dans la meme pose"],
  timeline: ["الخط الزمني", "Timeline", "Chronologie"],
  what_changed: ["ما الذي تغيّر؟", "What changed?", "Qu'est-ce qui a change ?"],
  baseline: ["خط الأساس", "Baseline", "Point de depart"],
  new_measurement: ["قياس جديد", "New measurement", "Nouvelle mesure"],
  save_measurement: ["حفظ القياس", "Save measurement", "Enregistrer la mesure"],
  percent_vs_previous: ["مقابل السابق", "vs previous", "par rapport a la periode precedente"],
  latest_measurements: ["آخر قياسات", "Latest measurements", "Dernieres mesures"],
  week_label: ["أسبوع", "week", "semaine"],
  until_label: ["حتى", "until", "jusqu'a"],
  add_weight_goal_measurements: ["أضف هدف وزن وقياسين", "Add a weight goal and two measurements", "Ajoutez un objectif de poids et deux mesures"],
  days_90: ["90 يومًا", "90 days", "90 jours"],
  newest_first: ["الأحدث أولًا في السجل", "Newest first in the log", "Les plus recentes d'abord"],
  body_measurements: ["قياسات الجسم", "Body measurements", "Mesures corporelles"],
  previous_month: ["الشهر السابق", "previous month", "mois precedent"],
  this_month: ["هذا الشهر", "this month", "ce mois-ci"],
  progress_empty: ["أضف قياسات أو سجّل حصة لتظهر قصتك هنا.", "Add measurements or log a workout to see your story here.", "Ajoutez des mesures ou une seance pour afficher votre progression ici."],
  database_ready_text: ["الجداول موجودة وقابلة للتوسعة.", "Database tables are ready and extensible.", "Les tables de donnees sont pretes et extensibles."],
  mobile_first_ready_text: ["تصميم mobile-first مع bottom tabs.", "Mobile-first design with bottom tabs.", "Design mobile-first avec navigation inferieure."],
  admin_ready_text: ["تقدر تدير البيانات من Django admin.", "Manage data from the Django admin.", "Gerez les donnees depuis l'administration Django."],
  live_session: ["الحصة المباشرة", "Live workout", "Seance en direct"],
  finish_session: ["إنهاء", "Finish", "Terminer"],
  completed: ["مكتملة", "Completed", "Terminee"],
  workout_progress: ["التقدم", "Progress", "Progression"],
  session_volume: ["حجم الحصة", "Session volume", "Volume de la seance"],
  connected: ["متصل", "Online", "Connecte"],
  offline: ["دون اتصال", "Offline", "Hors ligne"],
  previous_session: ["الحصة الماضية", "Previous session", "Seance precedente"],
  first_log: ["أول تسجيل", "First log", "Premier enregistrement"],
  proposed: ["المقترح", "Suggested", "Suggere"],
  set_label: ["المجموعة", "Set", "Serie"],
  weight_label: ["الوزن", "Weight", "Charge"],
  repetitions: ["التكرارات", "Reps", "Repetitions"],
  save_set: ["حفظ المجموعة", "Save set", "Enregistrer la serie"],
  projected_pr: ["هذه المجموعة تتجاوز رقمك الحالي", "This set beats your current record", "Cette serie depasse votre record actuel"],
  rest_time: ["وقت الراحة", "Rest time", "Temps de repos"],
  skip: ["تخطي", "Skip", "Passer"],
  rest_finished: ["انتهى وقت الراحة", "Rest time is over", "Le temps de repos est termine"],
  sync_complete: ["تمت مزامنة المجموعات المحفوظة دون اتصال", "Offline sets have been synced", "Les series hors ligne ont ete synchronisees"],
  set_saved: ["حُفظت المجموعة", "Set saved", "Serie enregistree"],
  set_queued: ["حُفظت على الجهاز وستتزامن عند عودة الاتصال", "Saved on this device and will sync when online", "Enregistree sur cet appareil, puis synchronisee en ligne"],
  waiting_sync: ["بانتظار المزامنة", "Waiting to sync", "En attente de synchronisation"],
  programs_title: ["برنامجي اليومي", "My daily plan", "Mon programme quotidien"],
  days_per_week: ["أيام أسبوعيًا", "days per week", "jours par semaine"],
  recommended_for_you: ["الأنسب لبياناتك", "Best match for you", "Le plus adapte a votre profil"],
  training_days: ["أيام تدريب", "training days", "jours d'entrainement"],
  daily_calories: ["السعرات اليومية", "Daily calories", "Calories quotidiennes"],
  daily_protein: ["البروتين اليومي", "Daily protein", "Proteines quotidiennes"],
  daily_carbs: ["الكارب اليومي", "Daily carbs", "Glucides quotidiens"],
  daily_water: ["الماء اليومي", "Daily water", "Eau quotidienne"],
  weekly_schedule: ["الجدول الأسبوعي", "Weekly schedule", "Planning hebdomadaire"],
  every_training_day: ["كل يوم، تمرينًا بتمرين", "Every day, exercise by exercise", "Chaque jour, exercice par exercice"],
  log_workout: ["سجّل تمرينك", "Log workout", "Noter la seance"],
  sets_short: ["مجموعات", "sets", "series"],
  reps_short: ["تكرار", "reps", "reps"],
  rest_short: ["راحة", "rest", "repos"],
  recovery_message: ["تعافَ جيدًا، امشِ قليلًا، وحضّر وجبات اليوم التالي.", "Recover well, take an easy walk and prepare tomorrow's meals.", "Recuperez, marchez tranquillement et preparez les repas de demain."],
  food_plan: ["خطة الأكل", "Food plan", "Plan alimentaire"],
  meals_for_targets: ["وجبات محسوبة لهدفك", "Meals calculated for your goal", "Repas calcules pour votre objectif"],
  portion_note: ["عدّل الكميات قليلًا حسب الجوع مع الحفاظ على إجمالي اليوم.", "Adjust portions slightly for hunger while keeping the daily total.", "Ajustez legerement les portions tout en gardant le total quotidien."],
  hydration_plan: ["توزيع الماء", "Hydration plan", "Plan d'hydratation"],
  hydration_note: ["وزّع الماء طوال اليوم، وأضف 500 مل في الأيام الحارة أو عند التعرق الشديد.", "Spread water through the day and add 500 ml on hot or high-sweat days.", "Repartissez l'eau dans la journee et ajoutez 500 ml s'il fait chaud."],
  after_waking: ["بعد الاستيقاظ", "After waking", "Au reveil"],
  before_noon: ["قبل الظهر", "Before noon", "Avant midi"],
  around_workout: ["حول التمرين", "Around training", "Autour de l'entrainement"],
  evening: ["في المساء", "In the evening", "Le soir"],
  exercise_library_title: ["مكتبة التمارين", "Exercise library", "Bibliotheque d'exercices"],
  search_exercise: ["ابحث عن تمرين أو عضلة", "Search exercise or muscle", "Chercher un exercice ou muscle"],
  all_equipment: ["كل المعدات", "All equipment", "Tout le materiel"],
  all_muscles: ["كل العضلات", "All muscles", "Tous les muscles"],
  filter: ["تصفية", "Filter", "Filtrer"],
  view_my_program: ["عرض برنامجي", "View my plan", "Voir mon programme"],
  technique_and_mistakes: ["الطريقة الصحيحة والأخطاء", "Technique and mistakes", "Technique et erreurs"],
  correct_form: ["التنفيذ الصحيح", "Correct form", "Bonne execution"],
  avoid_this: ["تجنّب", "Avoid", "A eviter"],
  log_this_exercise: ["سجّل هذا التمرين", "Log this exercise", "Noter cet exercice"],
  no_matching_exercises: ["لا توجد تمارين مطابقة. جرّب إزالة أحد الفلاتر.", "No matching exercises. Try removing a filter.", "Aucun exercice correspondant. Retirez un filtre."],
  previous: ["السابق", "Previous", "Precedent"],
  next: ["التالي", "Next", "Suivant"],
  page: ["صفحة", "Page", "Page"],
  complete_programs: ["برامج كاملة", "Complete plans", "Programmes complets"],
  training_food_water: ["تدريب + أكل + ماء في مكان واحد", "Training + food + water in one place", "Entrainement + repas + eau au meme endroit"],
  program_callout_text: ["اختر البرنامج المناسب وستجد تفاصيل كل يوم وكميات الوجبات ووقت الراحة.", "Choose a plan to see every day, meal quantity and rest time.", "Choisissez un programme pour voir les jours, les repas et les temps de repos."],
  open_programs: ["فتح البرامج", "Open plans", "Ouvrir les programmes"],
  body_scan_title: ["مسح الجسم", "Body scan", "Scan corporel"],
  new_scan: ["مسح جديد", "New scan", "Nouveau scan"],
  add_front_photo: ["أضف صورة أمامية", "Add a front photo", "Ajouter une photo de face"],
  choose_body_photo: ["اختر صورة واضحة", "Choose a clear photo", "Choisir une photo nette"],
  photo_guidance: ["قف مستقيمًا، استخدم إضاءة جيدة وخلفية بسيطة.", "Stand straight with good light and a simple background.", "Tenez-vous droit avec une bonne lumiere et un fond simple."],
  photo_private: ["الصورة خاصة بحسابك وتُستخدم لمتابعة تقدمك فقط.", "The photo is private to your account and only used for progress.", "La photo reste privee et sert uniquement au suivi."],
  analyze_and_save: ["حلّل واحفظ المسح", "Analyze and save scan", "Analyser et enregistrer"],
  analysis_complete: ["اكتمل التحليل", "Analysis complete", "Analyse terminee"],
  estimated_analysis: ["تحليل تقديري مبني على قياساتك وتوازن سجل تمارينك.", "An estimate based on your measurements and training balance.", "Estimation basee sur vos mesures et l'equilibre de vos entrainements."],
  body_fat_estimate: ["نسبة الدهون التقديرية", "Estimated body fat", "Masse grasse estimee"],
  balance_score: ["درجة التوازن", "Balance score", "Score d'equilibre"],
  strong_areas: ["المناطق الأقوى", "Stronger areas", "Zones les plus fortes"],
  focus_areas: ["مناطق التركيز", "Focus areas", "Zones a travailler"],
  improvement_plan: ["خطة التحسين", "Improvement plan", "Plan d'amelioration"],
  not_medical: ["هذه النتيجة تقديرية وليست تشخيصًا طبيًا أو بديلًا عن قياس مختص.", "This estimate is not a medical diagnosis or a substitute for professional measurement.", "Cette estimation n'est pas un diagnostic medical ni un remplacement d'une mesure professionnelle."],
  first_scan_title: ["نتيجتك ستظهر هنا", "Your result will appear here", "Votre resultat apparaitra ici"],
  first_scan_text: ["بعد رفع الصورة سنحفظ نقطة البداية ونقترح مناطق التركيز وخطة إعادة القياس.", "After upload, we save your baseline and suggest focus areas and a recheck plan.", "Apres l'envoi, nous enregistrons le point de depart et proposons les priorites."],
  scan_history: ["سجل المسح", "Scan history", "Historique des scans"],
  compare_progress: ["قارن تقدمك مع الوقت", "Compare progress over time", "Comparer les progres dans le temps"],
  weight_tracker_title: ["تتبع الأوزان", "Weight tracker", "Suivi des charges"],
  new_entry: ["إضافة جديدة", "New entry", "Nouvelle entree"],
  log_your_weight: ["سجّل وزنك في التمرين", "Log your exercise weight", "Noter votre charge"],
  save_workout: ["حفظ التمرين", "Save workout", "Enregistrer la seance"],
  automatic_pr_note: ["عند تجاوز أفضل وزن لديك، سنضيف رقمًا شخصيًا جديدًا تلقائيًا.", "When you beat your best weight, a new record is saved automatically.", "Quand vous depassez votre meilleure charge, un record est enregistre automatiquement."],
  your_equipment: ["أجهزتك وتمارينك", "Your machines and exercises", "Vos machines et exercices"],
  progressive_overload: ["التقدم في الأوزان", "Weight progression", "Progression des charges"],
  personal_records: ["الأرقام الشخصية", "Personal records", "Records personnels"],
  last_weight: ["آخر وزن", "Last weight", "Derniere charge"],
  best_weight: ["أفضل وزن", "Best weight", "Meilleure charge"],
  next_target: ["الهدف القادم", "Next target", "Prochain objectif"],
  last_used: ["آخر استخدام", "Last used", "Derniere utilisation"],
  add_new_weight: ["أضف وزنًا جديدًا", "Add a new weight", "Ajouter une charge"],
  start_tracking: ["ابدأ أول تمرين", "Start your first exercise", "Commencez votre premier exercice"],
  start_tracking_text: ["اختر تمرينًا من القائمة وسجّل الوزن، وسننشئ بطاقة تطور خاصة به.", "Choose an exercise and weight to create its progress card.", "Choisissez un exercice et une charge pour creer sa fiche de progression."],
  complete_history: ["السجل الكامل", "Full history", "Historique complet"],
  recent_sets: ["آخر المجموعات المسجلة", "Recent logged sets", "Dernieres series notees"],
  date: ["التاريخ", "Date", "Date"],
  exercise: ["التمرين", "Exercise", "Exercice"],
  choose_exercise_from_list: ["اختر تمرينًا من القائمة", "Choose an exercise from the list", "Choisissez un exercice dans la liste"],
  choose_exercise: ["اختر تمرينًا", "Choose an exercise", "Choisissez un exercice"],
  fat_loss_muscle_gain: ["خسارة الدهون وبناء العضلات", "Fat loss and muscle gain", "Perte de graisse et prise de muscle"],
  sets_reps: ["المجموعات × التكرارات", "Sets x reps", "Series x reps"],
  weight: ["الوزن", "Weight", "Charge"],
  volume: ["الحجم", "Volume", "Volume"],
  no_workout_history: ["لا يوجد سجل بعد.", "No history yet.", "Aucun historique."],
  records_title: ["الأرقام الشخصية", "Personal records", "Records personnels"],
  your_best: ["أفضل ما حققته", "Your all-time best", "Vos meilleurs resultats"],
  records_total: ["أرقام شخصية محفوظة من سجل تمارينك أو أضفتها بنفسك.", "Records saved from your workouts or added manually.", "Records issus de vos seances ou ajoutes manuellement."],
  add_record: ["إضافة رقم", "Add record", "Ajouter un record"],
  manual_record: ["إدخال يدوي", "Manual entry", "Saisie manuelle"],
  new_personal_record: ["رقم شخصي جديد", "New personal record", "Nouveau record personnel"],
  save_record: ["حفظ الرقم", "Save record", "Enregistrer le record"],
  automatic: ["تلقائي", "Automatic", "Automatique"],
  no_records_title: ["لم تسجّل رقمك الأول بعد", "No personal record yet", "Aucun record pour le moment"],
  no_records_text: ["سجّل وزنًا في صفحة تتبع الأوزان، وسيُنشأ الرقم تلقائيًا عندما تتجاوز أفضل نتيجة.", "Log a weight and your record will be created when you beat your best.", "Notez une charge et le record sera cree quand vous battrez votre meilleur resultat."],
  start_now: ["ابدأ الآن", "Start now", "Commencer"],
  dashboard_title: ["لوحة التحكم", "Dashboard", "Tableau de bord"],
  profile_title: ["الملف الشخصي", "Profile", "Profil"],
  nutrition_title: ["التغذية", "Nutrition", "Nutrition"],
  health_title: ["الحسابات الصحية", "Health calculations", "Calculs de sante"],
  progress_title: ["تتبع التقدم", "Progress tracking", "Suivi des progres"],
  calendar_title: ["التقويم", "Calendar", "Calendrier"],
  achievements_title: ["الإنجازات", "Achievements", "Reussites"],
  community_title: ["المجتمع", "Community", "Communaute"],
  add: ["إضافة", "Add", "Ajouter"],
  save: ["حفظ", "Save", "Enregistrer"],
  delete: ["حذف", "Delete", "Supprimer"],
  details: ["التفاصيل", "Details", "Details"],
  open_page: ["فتح الصفحة", "Open page", "Ouvrir la page"],
  no_items: ["لا توجد بيانات بعد.", "No data yet.", "Aucune donnee."],
  full_name: ["الاسم الكامل", "Full name", "Nom complet"],
  age: ["العمر", "Age", "Age"],
  gender: ["الجنس", "Gender", "Sexe"],
  height_cm: ["الطول (سم)", "Height (cm)", "Taille (cm)"],
  weight_kg: ["الوزن (كغ)", "Weight (kg)", "Charge (kg)"],
  body_fat: ["نسبة الدهون", "Body fat", "Masse grasse"],
  body_type: ["نوع الجسم", "Body type", "Morphologie"],
  experience_level: ["المستوى", "Experience level", "Niveau"],
  goal: ["الهدف", "Goal", "Objectif"],
  daily_activity: ["النشاط اليومي", "Daily activity", "Activite quotidienne"],
  injuries: ["الإصابات", "Injuries", "Blessures"],
  food_allergies: ["حساسية الطعام", "Food allergies", "Allergies alimentaires"],
  equipment_available: ["المعدات المتاحة", "Available equipment", "Materiel disponible"],
  avatar: ["الصورة الشخصية", "Avatar", "Photo de profil"],
  sets: ["المجموعات", "Sets", "Series"],
  reps: ["التكرارات", "Reps", "Repetitions"],
  notes: ["ملاحظات", "Notes", "Notes"],
  personal_plan: ["خطة شخصية مرنة", "Flexible personal plan", "Programme personnel flexible"],
  my_personal_plan: ["خطتي الشخصية", "My personal plan", "Mon programme personnel"],
  build_plan_title: ["ابنِ أسبوعك بالطريقة التي تناسبك", "Build a week that fits your life", "Construisez une semaine adaptee a votre rythme"],
  build_plan_text: ["اختر عدد الأيام، عضلات كل حصة، التمارين والآلات والوقت. تأجيل حصة لا يغيّر خطتك المعتادة للأسابيع القادمة.", "Choose your days, focus, exercises, machines and time. Postponing one workout will not change future weeks.", "Choisissez les jours, les muscles, les exercices, les machines et l'heure. Reporter une seance ne change pas les semaines suivantes."],
  create_my_plan: ["إنشاء خطتي", "Create my plan", "Creer mon programme"],
  edit_my_plan: ["تعديل خطتي", "Edit my plan", "Modifier mon programme"],
  exercise_machine_library: ["مكتبة التمارين والآلات", "Exercise and machine library", "Bibliotheque d'exercices et de machines"],
  plan_setup: ["إعداد الخطة", "Plan setup", "Configuration du programme"],
  design_week: ["صمّم أسبوعك التدريبي", "Design your training week", "Organisez votre semaine d'entrainement"],
  plan_name: ["اسم الخطة", "Plan name", "Nom du programme"],
  training_days_week: ["كم يومًا تتمرن أسبوعيًا؟", "How many days do you train per week?", "Combien de jours vous entrainez-vous par semaine ?"],
  remind_me: ["ذكّرني بموعد الحصة", "Remind me about workouts", "Me rappeler mes seances"],
  browser_notification_note: ["إشعار على هذا الجهاز أثناء فتح التطبيق", "Notification on this device while the app is open", "Notification sur cet appareil lorsque l'application est ouverte"],
  reminder_before: ["التذكير قبل الموعد", "Remind me before", "Me rappeler avant"],
  at_workout_time: ["عند الموعد", "At workout time", "A l'heure de la seance"],
  equipment_auto_note: ["تظهر الآلة المطلوبة تلقائيًا مع كل تمرين من المكتبة.", "The required machine appears automatically for every library exercise.", "La machine necessaire apparait automatiquement pour chaque exercice."],
  save_activate_plan: ["حفظ وتفعيل الخطة", "Save and activate plan", "Enregistrer et activer"],
  this_week: ["هذا الأسبوع", "This week", "Cette semaine"],
  weekly_commitment: ["التزامك الأسبوعي", "Your weekly commitment", "Votre engagement hebdomadaire"],
  sessions: ["حصص", "sessions", "seances"],
  enable_reminders: ["تفعيل التذكيرات", "Enable reminders", "Activer les rappels"],
  postponed: ["مؤجلة", "Postponed", "Reportee"],
  missed_this_week: ["فائتة هذا الأسبوع", "Missed this week", "Manquee cette semaine"],
  mark_done: ["أنجزتها", "Done", "Terminee"],
  postpone: ["تأجيل", "Postpone", "Reporter"],
  confirm: ["تأكيد", "Confirm", "Confirmer"],
  could_not_train: ["لم أستطع", "I couldn't train", "Je n'ai pas pu m'entrainer"],
  week_exception_note: ["التأجيل أو تفويت حصة يخص هذا الأسبوع فقط. سيعود جدولك المعتاد تلقائيًا في الأسبوع القادم.", "Postponing or missing a workout affects this week only. Your normal schedule returns automatically next week.", "Un report ou une seance manquee ne concerne que cette semaine. Votre planning habituel revient la semaine prochaine."],
  my_and_ready_plans: ["خطتي والقوالب الجاهزة", "My plan and ready-made plans", "Mon programme et les modeles"],
  choose_or_customize: ["استخدم خطتك أو اختر برنامجًا جاهزًا", "Use your plan or choose a ready-made one", "Utilisez votre programme ou choisissez un modele"],
  your_personal_plan: ["خطتك الشخصية", "Your personal plan", "Votre programme personnel"],
  active_plan: ["الخطة النشطة", "Active plan", "Programme actif"],
  use_this_plan: ["استخدام هذه الخطة", "Use this plan", "Utiliser ce programme"],
  go_to_today: ["الانتقال إلى تمرين اليوم", "Go to today's workout", "Voir la seance du jour"],
  exercises_and_machines: ["التمارين والآلات لكل حصة", "Exercises and machines for every workout", "Exercices et machines de chaque seance"],
  open_library: ["فتح المكتبة", "Open library", "Ouvrir la bibliotheque"],
  add_exercises: ["أضف تمارين الحصة", "Add workout exercises", "Ajouter les exercices"],
  training_day: ["يوم التدريب", "Training day", "Jour d'entrainement"],
  week_day: ["اليوم", "Day", "Jour"],
  workout_time: ["وقت التمرين", "Workout time", "Heure de la seance"],
  scheduled_at: ["موعد الحصة", "Workout time", "Heure de la seance"],
  session_name: ["ماذا ستتمرن؟", "What will you train?", "Quel entrainement ?"],
  session_name_example: ["مثال: صدر وترايسبس", "Example: Chest and triceps", "Exemple : pectoraux et triceps"],
  session_focus: ["هدف الحصة", "Workout focus", "Objectif de la seance"],
  session_focus_example: ["قوة، تضخيم، لياقة...", "Strength, hypertrophy, fitness...", "Force, hypertrophie, forme..."],
  choose_one_exercise: ["اختر تمرينًا واحدًا على الأقل لهذه الحصة.", "Choose at least one exercise for this workout.", "Choisissez au moins un exercice pour cette seance."],
  add_from_library: ["إضافة من مكتبة التمارين والآلات", "Add from exercise and machine library", "Ajouter depuis la bibliotheque"],
  rest_seconds: ["الراحة/ث", "Rest/sec", "Repos/sec"],
  complete_plan_error: ["أكمل كل يوم واختر أيامًا مختلفة وتمرينًا واحدًا على الأقل لكل حصة.", "Complete every day, use different weekdays and choose at least one exercise per workout.", "Completez chaque jour, choisissez des jours differents et au moins un exercice par seance."],
  workout_reminder_body: ["موعد حصتك الآن. افتح FitForge وابدأ التمرين!", "It is workout time. Open FitForge and get started!", "C'est l'heure de votre seance. Ouvrez FitForge et commencez !"],
  notifications_unsupported: ["هذا المتصفح لا يدعم الإشعارات.", "This browser does not support notifications.", "Ce navigateur ne prend pas en charge les notifications."],
  reminders_enabled_success: ["تم تفعيل تذكيرات التمارين على هذا الجهاز.", "Workout reminders are enabled on this device.", "Les rappels sont actives sur cet appareil."],
  monday: ["الاثنين", "Monday", "Lundi"],
  tuesday: ["الثلاثاء", "Tuesday", "Mardi"],
  wednesday: ["الأربعاء", "Wednesday", "Mercredi"],
  thursday: ["الخميس", "Thursday", "Jeudi"],
  friday: ["الجمعة", "Friday", "Vendredi"],
  saturday: ["السبت", "Saturday", "Samedi"],
  sunday: ["الأحد", "Sunday", "Dimanche"],
  barbell: ["بار أولمبي", "Barbell", "Barre"],
  dumbbells: ["دمبل", "Dumbbells", "Halteres"],
  dumbbell: ["دمبل", "Dumbbell", "Haltere"],
  cable: ["كابل", "Cable", "Poulie"],
  machine: ["آلة", "Machine", "Machine"],
  bodyweight: ["وزن الجسم", "Bodyweight", "Poids du corps"],
  current_plan: ["برنامجك الحالي", "Your current plan", "Votre programme actuel"],
  adopt_plan: ["اعتماد هذا البرنامج", "Use this program", "Adopter ce programme"],
  start_session_now: ["ابدأ الحصة الآن", "Start workout now", "Commencer la seance"],
  add_meal: ["إضافة وجبة", "Add a meal", "Ajouter un repas"],
  meal_log: ["سجل الوجبات", "Meal log", "Journal des repas"],
  food_database: ["قاعدة بيانات الأطعمة", "Food database", "Base de donnees alimentaires"],
  no_meals: ["لا توجد وجبات بعد.", "No meals yet.", "Aucun repas pour le moment."],
  edit_details: ["تعديل البيانات", "Edit details", "Modifier les informations"],
  save_profile: ["حفظ الملف", "Save profile", "Enregistrer le profil"],
  change_password: ["تغيير كلمة المرور", "Change password", "Changer le mot de passe"],
  notifications: ["الإشعارات", "Notifications", "Notifications"],
  my_account: ["حسابي", "My account", "Mon compte"],
  health_and_settings: ["الصحة والتقدم والإعدادات", "Health, progress and settings", "Sante, progression et parametres"],
  health_summary: ["ملخص الصحة", "Health summary", "Resume sante"],
  water: ["الماء", "Water", "Eau"],
  sleep: ["النوم", "Sleep", "Sommeil"],
  goals: ["الأهداف", "Goals", "Objectifs"],
  calories: ["السعرات", "Calories", "Calories"],
  protein: ["البروتين", "Protein", "Proteines"],
  carbs: ["الكارب", "Carbs", "Glucides"],
  fat: ["الدهون", "Fat", "Lipides"],
  last_30_days: ["آخر 30 يوم", "Last 30 days", "30 derniers jours"],
  active_days_note: ["الأيام المظلّلة = نشاط مسجّل", "Highlighted days have logged activity", "Les jours surlignes contiennent une activite"],
  no_activity_day: ["لا يوجد أي نشاط مسجّل في هذا اليوم.", "No activity was logged on this day.", "Aucune activite enregistree ce jour."],
  sign_up: ["إنشاء حساب", "Create account", "Creer un compte"],
  log_in: ["تسجيل الدخول", "Log in", "Se connecter"],
  email: ["البريد الإلكتروني", "Email", "E-mail"],
  name: ["الاسم", "Name", "Nom"],
  activities_by_day: ["كل نشاطاتك حسب اليوم", "All your activity by day", "Toutes vos activites par jour"],
  activity_factor: ["معامل النشاط", "Activity factor", "Facteur d'activite"],
  add_entry: ["إضافة سجل", "Add entry", "Ajouter une entree"],
  add_first_goal: ["أضف أول هدف.", "Add your first goal.", "Ajoutez votre premier objectif."],
  add_goal: ["إضافة هدف", "Add goal", "Ajouter un objectif"],
  all_achievements: ["كل الإنجازات", "All achievements", "Toutes les reussites"],
  already_have_account: ["لديك حساب؟ سجل الدخول", "Already have an account? Log in", "Vous avez deja un compte ? Connectez-vous"],
  basic_details: ["بياناتك الأساسية", "Your basic details", "Vos informations de base"],
  best_weights_reps: ["أفضل الأوزان والتكرارات", "Best weights and reps", "Meilleures charges et repetitions"],
  bmi_label: ["مؤشر كتلة الجسم", "Body mass index", "Indice de masse corporelle"],
  bmr_unit: ["kcal / يوم (أساسي)", "kcal / day (resting)", "kcal / jour (repos)"],
  calories_per_day: ["kcal / يوم", "kcal / day", "kcal / jour"],
  community_first: ["كن أول من يظهر هنا — سجّل نشاطك!", "Be the first here — log your activity!", "Soyez le premier ici — notez votre activite !"],
  current_goals: ["الأهداف الحالية", "Current goals", "Objectifs actuels"],
  daily_log_goal: ["السجل والهدف اليومي", "Daily log and target", "Journal et objectif quotidien"],
  day_streak: ["يوم متواصل", "day streak", "jours consecutifs"],
  eaten_today: ["مأكول اليوم", "Eaten today", "Consomme aujourd'hui"],
  food_click_hint: ["💡 اضغط على طعام لتعبئة بياناته في نموذج الإضافة تلقائياً.", "💡 Select a food to add its data to the form automatically.", "💡 Selectionnez un aliment pour remplir automatiquement le formulaire."],
  forgot_password: ["نسيت كلمة المرور؟", "Forgot password?", "Mot de passe oublie ?"],
  google_login: ["تسجيل بواسطة Google", "Continue with Google", "Continuer avec Google"],
  health_summary_note: ["BMI، الاحتياج والماكروز", "BMI, needs and macros", "IMC, besoins et macros"],
  height_label: ["الطول", "Height", "Taille"],
  home_hero_text: ["حسابات، عضويات، تغذية، تمارين، AI scanner، coach، community، premium ولوحة إدارة.", "Profiles, memberships, nutrition, training, AI scanner, coaching, community, premium and management.", "Profils, abonnements, nutrition, entrainement, scanner IA, coach, communaute, premium et gestion."],
  home_hero_title: ["كل تفاصيل الجيم في تطبيق ويب يشبه iPhone.", "Everything you need for training in an iPhone-style web app.", "Tout ce qu'il faut pour votre entrainement dans une app web style iPhone."],
  home_platform_title: ["منصة iPhone لأصحاب الجيم", "An iPhone-style fitness platform", "Une plateforme fitness style iPhone"],
  hours_label: ["ساعة", "hours", "heures"],
  hours_quality: ["الساعات والجودة", "Hours and quality", "Duree et qualite"],
  level_label: ["المستوى", "Level", "Niveau"],
  locked: ["مقفل", "Locked", "Verrouille"],
  log_label: ["السجل", "Log", "Journal"],
  login_heading: ["ادخل إلى حسابك", "Log in to your account", "Connectez-vous a votre compte"],
  longest_streak: ["أطول سلسلة", "Longest streak", "Plus longue serie"],
  main_goal_metrics: ["هدفك الرئيسي ومؤشرات الالتزام", "Main goal and consistency metrics", "Objectif principal et indicateurs de regularite"],
  meal_scan_details: ["السعرات، البروتين، الكارب، الدهون، السكر، الألياف، الصوديوم، ونسبة الدقة.", "Calories, protein, carbs, fat, sugar, fiber, sodium and confidence.", "Calories, proteines, glucides, lipides, sucre, fibres, sodium et fiabilite."],
  meal_scan_page: ["صفحة تصوير وتحليل الوجبة", "Meal photo and analysis", "Photo et analyse du repas"],
  meals_label: ["الوجبات", "Meals", "Repas"],
  measurements_over_time: ["الوزن والقياسات عبر الوقت", "Weight and measurements over time", "Poids et mensurations dans le temps"],
  new_account: ["إنشاء حساب جديد", "Create a new account", "Creer un nouveau compte"],
  new_goal: ["هدف جديد", "New goal", "Nouvel objectif"],
  no_achievements: ["لا توجد إنجازات بعد.", "No achievements yet.", "Aucune reussite pour le moment."],
  no_comments: ["لا تعليقات بعد.", "No comments yet.", "Aucun commentaire."],
  no_foods: ["لا توجد أطعمة بعد.", "No foods yet.", "Aucun aliment pour le moment."],
  no_logs: ["لا توجد سجلات بعد.", "No entries yet.", "Aucune entree pour le moment."],
  no_posts: ["لا توجد منشورات بعد.", "No posts yet.", "Aucune publication."],
  publish: ["نشر", "Publish", "Publier"],
  remaining: ["المتبقي", "Remaining", "Restant"],
  scan_focus_note: ["الصور والتناسق ونقاط التركيز", "Photos, balance and focus areas", "Photos, equilibre et priorites"],
  send: ["إرسال", "Send", "Envoyer"],
  share_result: ["نشر نتيجة", "Share a result", "Partager un resultat"],
  signup_heading: ["أنشئ حسابك", "Create your account", "Creez votre compte"],
  suggested_macros: ["تقسيم الماكروز المقترح", "Suggested macro split", "Repartition conseillee des macros"],
  target_label: ["هدف", "target", "objectif"],
  tdee_label: ["إجمالي الاستهلاك (TDEE)", "Total daily expenditure (TDEE)", "Depense quotidienne totale (TDEE)"],
  today_balance: ["ميزان اليوم", "Today's balance", "Bilan du jour"],
  unlocked: ["مفتوح", "Unlocked", "Debloque"],
  update: ["تحديث", "Update", "Mettre a jour"],
  water_amount: ["كمية الماء", "Water amount", "Quantite d'eau"],
  water_today: ["الماء اليوم", "Water today", "Eau aujourd'hui"],
  workouts_label: ["التمارين", "Workouts", "Seances"],
  xp_badges_level: ["XP والشارات والمستوى", "XP, badges and level", "XP, badges et niveau"],
  write_comment: ["اكتب تعليقاً...", "Write a comment...", "Ecrire un commentaire..."],
  first_name_label: ["الاسم الأول", "First name", "Prenom"],
  username_label: ["اسم المستخدم", "Username", "Nom d'utilisateur"],
  password_label: ["كلمة المرور", "Password", "Mot de passe"],
  password_confirm_label: ["تأكيد كلمة المرور", "Confirm password", "Confirmer le mot de passe"],
  male: ["ذكر", "Male", "Homme"],
  female: ["أنثى", "Female", "Femme"],
  other: ["آخر", "Other", "Autre"],
  beginner: ["مبتدئ", "Beginner", "Debutant"],
  intermediate: ["متوسط", "Intermediate", "Intermediaire"],
  advanced: ["محترف", "Advanced", "Avance"],
  gym_location: ["النادي", "Gym", "Salle"],
  home_location: ["المنزل", "Home", "Maison"],
  plan_saved_message: ["حُفظت خطتك الشخصية وأصبحت خطة تمرينك النشطة.", "Your personal plan was saved and activated.", "Votre programme personnel a ete enregistre et active."],
  plan_postponed_message: ["تم تأجيل هذه الحصة فقط؛ خطتك الأسبوعية الأساسية لم تتغير.", "Only this workout was postponed; your recurring weekly plan is unchanged.", "Seule cette seance est reportee ; votre planning hebdomadaire reste inchange."],
  plan_completed_message: ["أحسنت! تم تعليم الحصة كمكتملة.", "Great work! The workout was marked complete.", "Bravo ! La seance est marquee comme terminee."],
  plan_skipped_message: ["سُجّلت الحصة كفائتة لهذا الأسبوع فقط.", "The workout was marked missed for this week only.", "La seance est marquee comme manquee pour cette semaine seulement."],
  plan_reset_message: ["عادت الحصة إلى موعدها الأسبوعي الأصلي.", "The workout returned to its regular weekly time.", "La seance est revenue a son horaire hebdomadaire habituel."],
  setup_required: ["إعداد مطلوب", "Setup required", "Configuration requise"],
  connect_nvidia: ["ربط NVIDIA API", "Connect NVIDIA API", "Connecter l'API NVIDIA"],
  nvidia_key_note: ["أدخل مفتاح NVIDIA مرة واحدة ليتم حفظه في ملف .env المحلي وتشغيل تحليل الصور.", "Enter the NVIDIA key once to save it in the local .env file and enable image analysis.", "Saisissez la cle NVIDIA une fois pour l'enregistrer dans le fichier .env local et activer l'analyse."],
  save_key: ["حفظ المفتاح", "Save key", "Enregistrer la cle"],
  analysis_not_configured: ["خدمة التحليل غير مهيأة بعد. تواصل مع مشرف الموقع لتفعيلها.", "Image analysis is not configured yet. Contact the site administrator to enable it.", "L'analyse d'images n'est pas encore configuree. Contactez l'administrateur."],
  capture_meal: ["تصوير الوجبة", "Capture meal", "Photographier le repas"],
  ai_connected: ["AI مهيأ", "AI configured", "IA configuree"],
  ai_disconnected: ["AI غير متصل", "AI disconnected", "IA deconnectee"],
  camera: ["كاميرا", "Camera", "Camera"],
  capture: ["التقاط", "Capture", "Capturer"],
  upload_photo: ["رفع صورة", "Upload photo", "Importer une photo"],
  analyze: ["تحليل", "Analyze", "Analyser"],
  ready_to_analyze: ["جاهز للتحليل.", "Ready to analyze.", "Pret pour l'analyse."],
  add_api_key_note: ["أضف NVIDIA_API_KEY في .env لتفعيل التحليل الذكي.", "Add NVIDIA_API_KEY to .env to enable AI analysis.", "Ajoutez NVIDIA_API_KEY dans .env pour activer l'analyse IA."],
  result: ["النتيجة", "Result", "Resultat"],
  no_result: ["لا توجد نتيجة بعد", "No result yet", "Aucun resultat"],
  recent_analyses: ["آخر التحليلات", "Recent analyses", "Analyses recentes"],
  no_saved_analyses: ["لا توجد تحليلات محفوظة.", "No saved analyses.", "Aucune analyse enregistree."],
  image_ready: ["الصورة جاهزة للتحليل.", "The image is ready to analyze.", "L'image est prete pour l'analyse."],
  camera_open: ["الكاميرا مفتوحة.", "Camera is open.", "La camera est ouverte."],
  analyzing: ["جاري التحليل...", "Analyzing...", "Analyse en cours..."],
  finish_confirm: ["إنهاء الحصة وحفظ النتائج؟", "Finish the workout and save results?", "Terminer la seance et enregistrer les resultats ?"],
  seconds: ["ثانية", "seconds", "secondes"],
  today_recovery_plan: ["خطة اليوم تعافٍ", "Today's recovery plan", "Programme de recuperation du jour"],
  recovery_no_weights: ["درجة جاهزيتك أو يوم البرنامج لا يتطلبان مقاومة ثقيلة. امشِ 20 دقيقة وسجّل الماء والنوم.", "Your readiness or schedule does not call for heavy resistance today. Walk for 20 minutes and log water and sleep.", "Votre etat de forme ou le planning ne prevoit pas de charges lourdes. Marchez 20 minutes et notez l'eau et le sommeil."],
  back_to_today: ["العودة إلى اليوم", "Back to today", "Retour a aujourd'hui"],
  ingredient: ["مكوّن", "Ingredient", "Ingredient"],
  delete_meal_confirm: ["حذف هذه الوجبة؟", "Delete this meal?", "Supprimer ce repas ?"],
  forgot_password_title: ["نسيت كلمة المرور", "Forgot password", "Mot de passe oublie"],
  reset_password: ["استرجاع كلمة المرور", "Reset password", "Reinitialiser le mot de passe"],
  reset_password_note: ["اكتب بريدك وسنرسل رابط reset في console أثناء التطوير.", "Enter your email and a reset link will be printed to the development console.", "Saisissez votre e-mail ; un lien sera affiche dans la console de developpement."],
  send_reset_link: ["إرسال الرابط", "Send reset link", "Envoyer le lien"],
  password_changed: ["تم تغيير كلمة المرور", "Password changed", "Mot de passe modifie"],
  success: ["تم بنجاح", "Success", "Operation reussie"],
  new_password: ["كلمة مرور جديدة", "New password", "Nouveau mot de passe"],
  choose_new_password: ["اختر كلمة مرور جديدة", "Choose a new password", "Choisissez un nouveau mot de passe"],
  sent: ["تم الإرسال", "Sent", "Envoye"],
  check_email: ["راجع البريد", "Check your email", "Consultez votre e-mail"],
  check_email_note: ["إذا كان البريد موجودًا، ستجد رابط الاسترجاع في console.", "If the email exists, you will find the reset link in the console.", "Si l'e-mail existe, le lien de reinitialisation apparaitra dans la console."],
  management: ["الإدارة", "Management", "Gestion"],
  day_label: ["يوم", "day", "jour"],
  mobile_ui_note: ["Cards، blur، bottom tabs، وتجربة mobile-first.", "Cards, blur, bottom tabs and a mobile-first experience.", "Cartes, flou, navigation basse et experience mobile-first."],
  of_label: ["من", "of", "sur"],
  deadline: ["الموعد النهائي", "Deadline", "Echeance"],
  open_ended: ["مفتوح", "Open-ended", "Sans echeance"],
  delete_goal_confirm: ["حذف الهدف؟", "Delete this goal?", "Supprimer cet objectif ?"],
  delete_record_confirm: ["حذف هذا الرقم؟", "Delete this record?", "Supprimer ce record ?"],
  photographed_meal: ["وجبة مصورة", "Photographed meal", "Repas photographie"],
  menu_label: ["القائمة", "Menu", "Menu"],
  arabic_label: ["العربية", "Arabic", "Arabe"],
  logout_label: ["تسجيل الخروج", "Log out", "Se deconnecter"],
  bottom_navigation: ["التنقل السفلي", "Bottom navigation", "Navigation inferieure"],
  back_label: ["العودة", "Back", "Retour"],
  send_label: ["إرسال", "Send", "Envoyer"],
  like_label: ["إعجاب", "Like", "J'aime"],
  comments_label: ["التعليقات", "Comments", "Commentaires"],
  open_coach: ["فتح المدرب", "Open coach", "Ouvrir le coach"],
  body_preview: ["معاينة صورة الجسم", "Body photo preview", "Apercu de la photo du corps"],
  movement_video: ["فيديو الحركة", "Movement video", "Video du mouvement"],
  equipment_unavailable: ["الجهاز غير متاح", "Equipment unavailable", "Materiel indisponible"],
  delete_meal_label: ["حذف الوجبة", "Delete meal", "Supprimer le repas"],
  equipment_label: ["المعدات", "Equipment", "Materiel"],
  muscle_label: ["العضلة", "Muscle", "Muscle"],
  breakfast_choice: ["فطور", "Breakfast", "Petit-dejeuner"],
  lunch_choice: ["غداء", "Lunch", "Dejeuner"],
  dinner_choice: ["عشاء", "Dinner", "Diner"],
  gram_choice: ["غرام", "Gram", "Gramme"],
  milliliter_choice: ["مل", "Milliliter", "Millilitre"],
  piece_choice: ["قطعة", "Piece", "Piece"],
  cup_choice: ["كوب", "Cup", "Tasse"],
  serving_choice: ["حصة", "Serving", "Portion"],
  weight_goal_choice: ["هدف الوزن", "Weight goal", "Objectif de poids"],
  calories_goal_choice: ["هدف السعرات", "Calorie goal", "Objectif calorique"],
  protein_goal_choice: ["هدف البروتين", "Protein goal", "Objectif proteique"],
  water_goal_choice: ["هدف الماء", "Water goal", "Objectif d'hydratation"],
  sleep_goal_choice: ["هدف النوم", "Sleep goal", "Objectif de sommeil"],
  workouts_goal_choice: ["هدف التمارين", "Workout goal", "Objectif de seances"],
  max_weight_choice: ["أعلى وزن", "Maximum weight", "Charge maximale"],
  max_reps_choice: ["أكبر عدد تكرارات", "Maximum reps", "Repetitions maximales"],
  best_volume_choice: ["أكبر حجم تدريبي", "Best training volume", "Meilleur volume d'entrainement"],
  rating_poor: ["1 - ضعيف", "1 - Poor", "1 - Faible"],
  rating_excellent: ["5 - ممتاز", "5 - Excellent", "5 - Excellent"],
  signup_success_message: ["تم إنشاء الحساب بنجاح.", "Your account was created successfully.", "Votre compte a ete cree avec succes."],
  readiness_error_message: ["راجع قيم فحص الجاهزية.", "Review your readiness values.", "Verifiez les valeurs de preparation."],
  profile_updated_message: ["تم تحديث الملف الشخصي.", "Profile updated.", "Profil mis a jour."],
  achievement_unlocked_prefix: ["🎉 فتحت إنجازاً جديداً:", "🎉 New achievement unlocked:", "🎉 Nouveau succes debloque :"],
  achievement_unlocked_plain_prefix: ["فتحت إنجازاً جديداً:", "New achievement unlocked:", "Nouveau succes debloque :"],
  meal_added_message: ["تمت إضافة الوجبة.", "Meal added.", "Repas ajoute."],
  meal_deleted_message: ["تم حذف الوجبة.", "Meal deleted.", "Repas supprime."],
  template_plan_adopted_message: ["تم اعتماد البرنامج في ملفك الشخصي.", "The plan was added to your profile.", "Le programme a ete ajoute a votre profil."],
  plan_read_error: ["تعذر قراءة الخطة. أعد المحاولة.", "The plan could not be read. Try again.", "Le programme n'a pas pu etre lu. Reessayez."],
  plan_days_error: ["اختر من يوم واحد إلى 7 أيام تدريب وأكمل بيانات كل يوم.", "Choose 1 to 7 training days and complete every day.", "Choisissez de 1 a 7 jours d'entrainement et completez chaque jour."],
  reminder_time_error: ["وقت التذكير يجب أن يكون بين لحظة التمرين و24 ساعة قبله.", "The reminder must be between workout time and 24 hours before it.", "Le rappel doit etre programme entre l'heure de la seance et 24 heures avant."],
  plan_validation_error: ["راجع أيام الخطة: اختر يومًا مختلفًا، وقتًا، وتمرينًا واحدًا على الأقل لكل حصة.", "Review the plan: use different days, choose a time and add at least one exercise to every workout.", "Verifiez le programme : jours differents, heure et au moins un exercice par seance."],
  unavailable_exercise_error: ["تحتوي الخطة على تمرين غير متاح. اختر التمارين مجددًا.", "The plan contains an unavailable exercise. Choose the exercises again.", "Le programme contient un exercice indisponible. Choisissez a nouveau les exercices."],
  plan_event_error: ["تعذر تحديث الحصة. راجع التاريخ وحاول مجددًا.", "The workout could not be updated. Check the date and try again.", "La seance n'a pas pu etre mise a jour. Verifiez la date et reessayez."],
  workout_logged_message: ["تم تسجيل التمرين.", "Workout logged.", "Seance enregistree."],
  new_record_message: ["رقم شخصي جديد! تم تحديث أفضل وزن تلقائيًا.", "New personal record! Your best weight was updated automatically.", "Nouveau record personnel ! Votre meilleure charge a ete mise a jour automatiquement."],
  measurement_saved_message: ["تم حفظ القياس.", "Measurement saved.", "Mesure enregistree."],
  record_deleted_message: ["تم حذف الرقم القياسي.", "Personal record deleted.", "Record personnel supprime."],
  record_added_message: ["تمت إضافة الرقم القياسي.", "Personal record added.", "Record personnel ajoute."],
  scan_saved_message: ["تم حفظ المسح وإنشاء خطة التحسين.", "Scan saved and improvement plan created.", "Scan enregistre et plan d'amelioration cree."],
  goal_deleted_message: ["تم حذف الهدف.", "Goal deleted.", "Objectif supprime."],
  goal_added_message: ["تمت إضافة الهدف.", "Goal added.", "Objectif ajoute."],
  progress_updated_message: ["تم تحديث التقدم.", "Progress updated.", "Progression mise a jour."],
  comment_added_message: ["تمت إضافة التعليق.", "Comment added.", "Commentaire ajoute."],
  post_published_message: ["تم نشر المنشور.", "Post published.", "Publication publiee."],
  admin_key_only_error: ["إدارة مفتاح التحليل متاحة للمشرف فقط.", "Only an administrator can manage the analysis key.", "Seul un administrateur peut gerer la cle d'analyse."],
  dev_key_only_error: ["حفظ المفتاح من الواجهة متاح فقط في وضع التطوير.", "Saving the key from the UI is only available in development mode.", "L'enregistrement de la cle depuis l'interface est reserve au mode developpement."],
  invalid_nvidia_key: ["مفتاح NVIDIA غير صالح.", "Invalid NVIDIA key.", "Cle NVIDIA non valide."],
  nvidia_key_saved: ["تم حفظ مفتاح NVIDIA محلياً. يمكنك التحليل الآن.", "The NVIDIA key was saved locally. Analysis is now available.", "La cle NVIDIA a ete enregistree localement. L'analyse est disponible."],
  scan_meal_added: ["تمت إضافة الوجبة إلى اليوم.", "The meal was added to today.", "Le repas a ete ajoute a aujourd'hui."],
  meal_analyzed: ["تم تحليل الوجبة. راجع القيم قبل إضافتها.", "Meal analyzed. Review the values before adding it.", "Repas analyse. Verifiez les valeurs avant de l'ajouter."],
  clear_meal_image_error: ["اختر صورة واضحة للوجبة.", "Choose a clear meal photo.", "Choisissez une photo claire du repas."],
  no_swap_error: ["لا يوجد بديل مناسب منشور لهذا التمرين.", "No suitable published alternative is available for this exercise.", "Aucune alternative publiee adaptee n'est disponible pour cet exercice."],
  new_records_prefix: ["أرقام شخصية جديدة:", "New personal records:", "Nouveaux records personnels :"],
  workout_complete_message: ["اكتملت الحصة وحُفظت كل المجموعات في سجل تقدمك.", "Workout completed and all sets were saved to your progress log.", "Seance terminee et toutes les series ont ete enregistrees dans votre suivi."],
};

const languageCodes = ["ar", "en", "fr"];
const sourceToKey = new Map();
Object.entries(translations).forEach(([key, values]) => {
  values.forEach((value) => sourceToKey.set(value.toLocaleLowerCase(), key));
});

const findTranslationKey = (source) => {
  const normalized = source.trim().replace(/[:：]$/, "").trim().toLocaleLowerCase();
  return sourceToKey.get(normalized);
};

const translateLegacyText = (languageIndex) => {
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      if (!node.textContent.trim()) return NodeFilter.FILTER_REJECT;
      if (["SCRIPT", "STYLE"].includes(node.parentElement?.tagName)) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    },
  });
  let node = walker.nextNode();
  while (node) {
    const raw = node.textContent;
    const trimmed = raw.trim();
    const key = node.__fitforgeTranslationKey || findTranslationKey(trimmed);
    if (key && translations[key]) {
      node.__fitforgeTranslationKey = key;
      const leading = raw.match(/^\s*/)?.[0] || "";
      const trailing = raw.match(/\s*$/)?.[0] || "";
      const colon = /[:：]\s*$/.test(trimmed) ? ":" : "";
      node.textContent = `${leading}${translations[key][languageIndex]}${colon}${trailing}`;
    }
    node = walker.nextNode();
  }
};

const translateLegacyAttributes = (languageIndex) => {
  document.querySelectorAll("[aria-label], [title], input[placeholder], input[type='submit'][value]").forEach((element) => {
    const attributes = ["aria-label", "title", "placeholder", "value"];
    attributes.forEach((attribute) => {
      if (!element.hasAttribute(attribute)) return;
      const cacheKey = `fitforge${attribute.replace(/[^a-z]/gi, "")}Key`;
      const key = element.dataset[cacheKey] || findTranslationKey(element.getAttribute(attribute));
      if (key && translations[key]) {
        element.dataset[cacheKey] = key;
        element.setAttribute(attribute, translations[key][languageIndex]);
      }
    });
  });
};

const translateFlashMessages = (languageIndex) => {
  const phrases = Object.values(translations).sort((a, b) => b[0].length - a[0].length);
  document.querySelectorAll(".messages p").forEach((element) => {
    if (!element.dataset.fitforgeOriginalMessage) element.dataset.fitforgeOriginalMessage = element.textContent;
    let result = element.dataset.fitforgeOriginalMessage;
    phrases.forEach((values) => { result = result.replaceAll(values[0], values[languageIndex]); });
    element.textContent = result;
  });
};

const applyLanguage = (language) => {
  const safeLanguage = languageCodes.includes(language) ? language : "ar";
  const languageIndex = languageCodes.indexOf(safeLanguage);
  document.documentElement.lang = safeLanguage;
  document.documentElement.dir = safeLanguage === "ar" ? "rtl" : "ltr";
  const titleKey = document.documentElement.dataset.titleTranslationKey || findTranslationKey(document.title);
  if (titleKey && translations[titleKey]) {
    document.documentElement.dataset.titleTranslationKey = titleKey;
    document.title = translations[titleKey][languageIndex];
  }

  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const values = translations[element.dataset.i18n];
    if (values) element.textContent = values[languageIndex];
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
    const values = translations[element.dataset.i18nPlaceholder];
    if (values) element.placeholder = values[languageIndex];
  });
  document.querySelectorAll("[data-ar][data-en][data-fr]").forEach((element) => {
    element.textContent = element.dataset[safeLanguage] || element.dataset.ar;
  });
  document.querySelectorAll("[data-language]").forEach((button) => {
    const active = button.dataset.language === safeLanguage;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  });
  const locale = safeLanguage === "fr" ? "fr-FR" : safeLanguage === "en" ? "en-US" : "ar-MA";
  document.querySelectorAll("[data-localized-date]").forEach((element) => {
    const date = new Date(`${element.dataset.localizedDate}T12:00:00`);
    const format = element.dataset.dateFormat;
    const options = format === "full"
      ? { weekday: "long", day: "numeric", month: "long", year: "numeric" }
      : { weekday: "long", day: "2-digit", month: "long" };
    element.textContent = new Intl.DateTimeFormat(locale, options).format(date);
  });
  translateFlashMessages(languageIndex);
  translateLegacyText(languageIndex);
  translateLegacyAttributes(languageIndex);
  const localizedChoices = {
    gender: { male: translations.male, female: translations.female, other: translations.other },
    experience_level: { beginner: translations.beginner, intermediate: translations.intermediate, advanced: translations.advanced },
    body_type: {
      ectomorph: ["نحيف البنية", "Ectomorph", "Ectomorphe"],
      mesomorph: ["رياضي البنية", "Mesomorph", "Mesomorphe"],
      endomorph: ["ممتلئ البنية", "Endomorph", "Endomorphe"],
    },
    daily_activity: {
      sedentary: ["خامل", "Sedentary", "Sedentaire"], light: ["خفيف", "Light", "Legere"],
      moderate: ["متوسط", "Moderate", "Moderee"], active: ["نشط", "Active", "Active"],
      very_active: ["عالي جداً", "Very active", "Tres active"],
    },
    equipment_available: {
      gym: ["النادي", "Gym", "Salle"], home: ["المنزل", "Home", "Maison"],
      both: ["النادي والمنزل", "Gym and home", "Salle et maison"],
    },
    meal_type: {
      breakfast: translations.breakfast_choice, lunch: translations.lunch_choice,
      dinner: translations.dinner_choice, snack: ["Snack", "Snack", "Collation"],
    },
    unit: {
      g: translations.gram_choice, ml: translations.milliliter_choice, piece: translations.piece_choice,
      cup: translations.cup_choice, serving: translations.serving_choice,
    },
    goal_type: {
      weight: translations.weight_goal_choice, calories: translations.calories_goal_choice,
      protein: translations.protein_goal_choice, water: translations.water_goal_choice,
      sleep: translations.sleep_goal_choice, workouts: translations.workouts_goal_choice,
    },
    record_type: {
      max_weight: translations.max_weight_choice, max_reps: translations.max_reps_choice,
      best_volume: translations.best_volume_choice,
    },
  };
  Object.entries(localizedChoices).forEach(([field, choices]) => {
    document.querySelectorAll(`select[name="${field}"], select[name$="-${field}"]`).forEach((select) => {
      Object.entries(choices).forEach(([value, labels]) => {
        const option = [...select.options].find((item) => item.value === value);
        if (option) option.textContent = labels[languageIndex];
      });
    });
    document.querySelectorAll(`[data-choice-field="${field}"]`).forEach((element) => {
      const labels = choices[element.dataset.choiceValue];
      if (labels) element.textContent = labels[languageIndex];
    });
  });
  document.querySelectorAll('input[name="goal"]').forEach((input) => {
    const values = translations.fat_loss_muscle_gain;
    if (values.some((value) => value === input.value)) input.value = values[languageIndex];
  });
  window.fitforgeLanguage = safeLanguage;
  window.fitforgeTranslate = (key) => translations[key]?.[languageIndex] || key;
  document.cookie = `fitforge_language=${safeLanguage};path=/;max-age=31536000;SameSite=Lax`;
  try { localStorage.setItem("fitforge_language", safeLanguage); } catch (_) { /* storage may be disabled */ }
  document.dispatchEvent(new CustomEvent("fitforge:languagechange", { detail: { language: safeLanguage } }));
};

let savedLanguage = "ar";
try { savedLanguage = localStorage.getItem("fitforge_language") || "ar"; } catch (_) { /* use Arabic */ }
applyLanguage(savedLanguage);

document.querySelectorAll("[data-language]").forEach((button) => {
  button.addEventListener("click", () => applyLanguage(button.dataset.language));
});

const showWorkoutReminder = async (title) => {
  const body = window.fitforgeTranslate?.("workout_reminder_body") || "It is workout time. Open FitForge and get started!";
  const registration = await navigator.serviceWorker?.ready.catch(() => null);
  if (registration?.showNotification) {
    registration.showNotification(title, { body, tag: `fitforge-${title}` });
  } else if ("Notification" in window) {
    new Notification(title, { body });
  }
};

const scheduledWorkoutReminders = new Set();

window.fitforgeScheduleReminders = () => {
  if (!("Notification" in window) || Notification.permission !== "granted") return;
  document.querySelectorAll("[data-plan-reminder]").forEach((element) => {
    if (element.dataset.reminderScheduled === "true") return;
    const at = new Date(`${element.dataset.reminderDate}T${element.dataset.reminderTime}:00`);
    at.setMinutes(at.getMinutes() - Number(element.dataset.reminderMinutes || 0));
    const delay = at.getTime() - Date.now();
    const reminderTitle = () => {
      const language = window.fitforgeLanguage || "ar";
      const suffix = language === "en" ? "En" : language === "fr" ? "Fr" : "Ar";
      return element.dataset[`reminderTitle${suffix}`] || element.dataset.reminderTitleAr || "FitForge";
    };
    const reminderKey = `${at.toISOString()}-${element.dataset.reminderTitleAr}`;
    if (delay > 0 && delay < 2147483647 && !scheduledWorkoutReminders.has(reminderKey)) {
      element.dataset.reminderScheduled = "true";
      scheduledWorkoutReminders.add(reminderKey);
      setTimeout(() => showWorkoutReminder(reminderTitle()), delay);
    }
  });
};

window.fitforgeScheduleReminders();
