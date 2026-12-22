// Diet Coach UI v0.3.0. No framework: small DOM builder, keyed list sync, hash routing.

const APP_VERSION = "v0.3.0";

const STR = {
  en: {
    tab_today: "Today", tab_log: "Batch", date_label: "Date", empty_cta: "Log a meal", tab_trends: "Trends", tab_me: "Me", lang_other: "中文",
    today: "Today", yesterday: "Yesterday", prev_day: "Previous day", next_day: "Next day", jump_today: "Jump to today", choose_date: "Choose date",
    theme_dark: "Switch to dark mode", theme_light: "Switch to light mode", close: "Close", zoom_photo: "View full photo",
    prev_photo: "Previous photo", next_photo: "Next photo",
    kcal: "kcal", eaten: "eaten", of_target: (t) => `of ${t} kcal`, left: (n) => `${n} left`, over: (n) => `${n} over`,
    macro_left: (n) => `${n}g left`, macro_over: (n) => `+${n}g`,
    carbs: "Carbs", protein: "Protein", fat: "Fat", energy: "Energy",
    carbs_s: "C", protein_s: "P", fat_s: "F",
    nudge: "Add your body details to get daily targets and advice that fits you.", nudge_cta: "Set up",
    log_title: "Log a meal", add_photo: "Take or choose photos", drop_hint: "or drag & drop / paste an image",
    quick_photo: "Add photo", quick_title_today: "Log a meal", quick_title_past: (d) => `Log for ${d}`,
    quick_ctx_past: (d) => `Logging to ${d}`,
    quick_hint: "Drop or paste a photo anytime. Use Batch for multiple meals.",
    move_to_batch: "Split into batch upload", photo_cap_meal: (n) => `Up to ${n} photos per meal.`,
    batch_title: "Batch upload", batch_lede: "Select multiple meal photos at once. Each photo is logged as its own meal using its EXIF capture date and time.",
    batch_mode_group: "Batch upload type", batch_mode_photo: "Meal photos", batch_mode_label: "Nutrition labels",
    batch_add: "Choose photos (up to 20)", batch_add_label: "Choose nutrition label photos (up to 20)",
    batch_need: "Add at least one photo first.", batch_fallback_label: "Default date & time (for photos without timestamps)",
    batch_summary: (n, days, missing) => `${n} ${n === 1 ? "photo" : "photos"} · ${days} ${days === 1 ? "day" : "days"}${missing ? ` · ${missing} without timestamp (uses default below)` : ""}`,
    batch_analyze_empty: "Batch analyze",
    remove_photo: "Remove photo", remove_photos: "Remove all photos",
    add_more: "Add more", no_time: "no time", analyze_n: (n) => (n === 1 ? "Analyze 1 meal" : `Analyze ${n} meals`), uploading: (i, n) => `Uploading ${i} of ${n}…`,
    merge_hint: (n) => `${n} photos will be analyzed together as one meal.`,
    share_label: "Who shared this meal?", share_solo: "Just me", share_n: (n) => `÷${n}`, share_custom: "Other", share_custom_aria: "Number of people sharing",
    share_note_ph: "e.g. I ate mostly fish and greens, skipped rice, had 1 drink…", shared_tag: (n) => `÷${n} shared`,
    merge_cta: "Merge into shared meal", merge_title: "Merge into one meal",
    merge_count: (n, p) => (p ? `${n} selected · ${p} photos` : `${n} selected`),
    merge_go: "Merge & re-analyze", merge_done: "Merged — re-analyzing now",
    merge_too_many: (max) => `At most ${max} photos can be combined into one meal.`,
    merge_note_label: "Notes for the merged meal (optional)",
    analyze_photos: (n) => `Analyze meal (${n} photos)`, analyze_shared: (s) => `Analyze shared meal (÷${s})`,
    analyze_shared_photos: (s, n) => `Analyze shared (÷${s} · ${n} photos)`,
    batch_done: (n, d) => (d > 1 ? `${n} meals added across ${d} days` : `${n} meals added`),
    batch_failed: (n) => `${n} of the photos didn't upload. They're still here, so you can try again.`, batch_cap: (n) => `Up to ${n} photos at a time.`,
    mode_group: "Logging method", types_group: "Meal type", range_group: "Trend time range",
    mode_photo: "Photo", mode_label: "Label", mode_text: "Describe", describe_label: "What did you eat?",
    describe_ph: "A bowl of beef noodle soup, a side of greens, a large bubble tea with half sugar…", need_text: "Describe what you ate first.",
    note_label: "Anything the photo can't show?", note_ph: "Half the rice, no sugar in the tea, fried in butter…",
    time_label: "Time", analyze: "Analyze meal", need_input: "Add a photo or describe the meal first.",
    log_for_day: (d) => `Logging for ${d}`, use_today: "Switch to today",
    breakfast: "Breakfast", lunch: "Lunch", dinner: "Dinner", snack: "Snack",
    meals_title: "Meals", meals_today_title: "Meals", meals_past_title: "Meals",
    empty_title: "Nothing logged yet", empty_body: "Snap your plate and the numbers land here.",
    analyzing: "Reading your plate…", analyzing_text: "Working out the numbers…", writing_advice: "Writing your advice…",
    failed: "Couldn't analyze this one", retry: "Try again", not_food: "No food found here",
    err_timeout: "The AI took too long to answer.", err_interrupted: "The server restarted mid-analysis.",
    err_cli: "The AI CLI isn't available on the server.", err_net: "Can't reach the server. Check Tailscale and try again.",
    item: "Item", advice: "Advice for you", guess: "Estimate confidence", low: "low", medium: "medium", high: "high",
    correct: "Fix with AI", correct_ph: "What's off? e.g. it was two eggs, the rice was brown rice", reanalyze: "Re-analyze", cancel: "Cancel",
    photo_date: (d, tm) => `Using the photo's own time: ${d}, ${tm}`,
    del: "Delete", deleted: "Meal removed", undo: "Undo", your_note: "Your note",
    coach_title: "Coach's take on the day", coach_lede: "A read of the whole day against your targets, with a suggestion for what to eat next.",
    coach_cta: "Review my day", coach_again: "Review again", coach_busy: "Looking over your day…", coach_need: "Log a meal first, then ask for a review.",
    wins: "Going well", fixes: "Worth changing", next_meal: "Next meal",
    trends_title: "Trends", d7: "7 days", d14: "14 days", d30: "30 days",
    avg_kcal: "Avg energy", avg_protein: "Avg protein", days_logged: "Days logged", meals_logged: "Meals logged",
    avg_note: (n) => `Daily averages across ${n} logged ${n === 1 ? "day" : "days"}. Tap any bar or row to inspect that day.`,
    n_meals: (n) => (n === 1 ? "1 meal" : `${n} meals`), per_day: "/day", target: "target",
    no_trend: "No meals logged in this range yet.", as_table: "Show as table", date: "Date", meals_n: "Meals",
    pct_target: (p) => `${p}% of target`, not_logged: "not logged", open_day: "Open day",
    weight_trend: "Weight trend", weight_recent: "Recent weigh-ins",
    me_title: "About you", me_lede: "Targets and advice are worked out from this. It stays on your own machine.",
    f_sex: "Sex", male: "Male", female: "Female", f_birth: "Birth year", f_height: "Height (cm)", f_weight: "Weight (kg)",
    f_fat: "Body fat % (optional)", f_activity: "Activity", f_goal: "Goal",
    sedentary: "Mostly sitting", light: "Light: exercise 1 to 3 days a week", moderate: "Moderate: exercise 3 to 5 days a week", active: "Very active: hard training most days",
    lose: "Lose fat", maintain: "Maintain", gain: "Build muscle",
    f_conditions: "Health conditions", f_conditions_ph: "High blood pressure, prediabetes, gout, kidney issues…",
    f_prefs: "Diet preferences and allergies", f_prefs_ph: "Vegetarian, lactose intolerant, eat out for lunch…",
    save: "Save", saved: "Saved. Targets updated.", fix_fields: "Check the highlighted fields above.",
    err_required: "Required", err_range: (lo, hi) => `Enter ${lo}–${hi}`, err_choose: "Please choose one",
    targets_title: "Your daily targets", targets_empty: "Fill in the form and your daily energy and macro targets appear here.",
    bmr: "Resting burn (BMR)", tdee: "Daily burn (TDEE)", bmi: "BMI", age: "Age",
    targets_fine: "Estimated with standard formulas (Mifflin-St Jeor, or Katch-McArdle when body fat is given). A starting point, not a prescription.",
    again: "Log again", again_done: "Added to today", edit: "Edit", edit_hint: "Change a weight and that item's numbers scale with it.",
    edit_remove: (n) => `Remove ${n}`, edit_keep_one: "Keep at least one item, or delete the meal instead.", edit_bad: "Check the weights, date and time.",
    edit_saved: "Meal updated", edited: "adjusted by hand", fav_add: "Favourite", fav_on: "Favourited",
    favs_title: "Favourites", favs_lede: "Tap one to log it at the date and time below. No waiting.",
    fav_cat_group: "Favourite category", fav_all: "All", fav_breakfast: "Breakfast", fav_main: "Meals", fav_snack: "Snacks", fav_drink: "Drinks",
    fav_logged: (n) => `${n} added`, fav_remove: (n) => `Remove ${n} from favourites`, fav_removed: "Removed from favourites",
    label_photo: "Photograph the nutrition label", label_note: "How much of it did you eat?",
    label_ph: "The whole pack, half the bag, 2 of the 5 servings…", analyze_label: "Read label", analyzing_label: "Reading the label…", need_label: "Add a photo of the nutrition label first.",
    next_title: "What should I eat next?", next_lede: "Three ideas that fit what's left of today.",
    next_left: (k, c, p, f) => `Left today: ${k} kcal · carbs ${c} g · protein ${p} g · fat ${f} g`,
    next_note_label: "Where you are or what you feel like (optional)",
    next_ph: "e.g. near a convenience store, craving something warm", next_menu: "Add a menu photo", next_menu_on: "Menu photo added.", next_menu_x: "Remove",
    next_cta: "Suggest", next_again: "Suggest again", next_busy: "Thinking it over…", next_stale: "Suggested before your latest meal. Ask again for an update.",
    week_title: "Coach's take on the week", week_lede: "Patterns across the last 7 days that a single day can't show, and one change for next week.",
    week_cta: "Review my week", week_busy: "Looking over your week…", week_need: "Log a few meals this week, then ask for a review.", patterns: "Patterns", one_change: "One change for next week",
    weight_title: "Weight check", weight_lede: "Log your weight now and then, and your energy target is checked against your real trend.",
    weight_today: "Today's weight (kg)", weight_log: "Log", weight_logged: "Weight logged",
    wc_need: (n, need, days) => `${n} of ${need} weigh-ins so far. Once there are ${need} spread over ${days} days, the trend can be read.`,
    wc_trend: (a, b, r) => `${a} → ${b} kg, about ${r} kg a week.`, wc_on_track: "That matches your goal, so the target stays.",
    wc_down: (d, n, aim) => `Your goal calls for about ${aim} kg a week. Lowering the target by ${d} kcal, to ${n}, should get you there.`,
    wc_up: (d, n, aim) => `Your goal calls for about ${aim} kg a week. Raising the target by ${d} kcal, to ${n}, should get you there.`,
    wc_over: (avg, tg) => `You're averaging ${avg} kcal on logged days, above your ${tg} target. The target is fine: eating closer to it comes first.`,
    wc_under: (avg, tg) => `You're averaging ${avg} kcal on logged days, below your ${tg} target. Eat up to the target before changing it.`,
    wc_diary: (n, days) => `That's off your goal, but meals are logged on only ${n} of those ${days} days, so there's no telling whether the target or the eating is behind it. Log most days and this will say which.`,
    wc_apply: "Use the new target", wc_applied: "Target updated", adjusted: (d) => `Includes ${d} kcal from your weight trend.`, adjust_reset: "Back to the formula",
  },
  zh: {
    tab_today: "今天", tab_log: "批次上傳", date_label: "日期", empty_cta: "記錄一餐", tab_trends: "趨勢", tab_me: "我", lang_other: "EN",
    today: "今天", yesterday: "昨天", prev_day: "前一天", next_day: "後一天", jump_today: "回到今天", choose_date: "選擇日期",
    theme_dark: "切換深色模式", theme_light: "切換淺色模式", close: "關閉", zoom_photo: "檢視完整照片",
    prev_photo: "上一張照片", next_photo: "下一張照片",
    kcal: "大卡", eaten: "已攝取", of_target: (t) => `目標 ${t} 大卡`, left: (n) => `還剩 ${n}`, over: (n) => `超過 ${n}`,
    macro_left: (n) => `剩 ${n}g`, macro_over: (n) => `+${n}g`,
    carbs: "碳水", protein: "蛋白質", fat: "脂肪", energy: "熱量",
    carbs_s: "碳", protein_s: "蛋", fat_s: "脂",
    nudge: "填寫身體資料，就能得到每日目標與適合你的建議。", nudge_cta: "去設定",
    log_title: "記錄一餐", add_photo: "拍照或選擇照片（可多張合併同餐）", drop_hint: "或拖放、貼上圖片",
    quick_photo: "拍照 / 上傳", quick_title_today: "記錄餐點", quick_title_past: (d) => `補記 ${d} 的餐點`,
    quick_ctx_past: (d) => `將記在 ${d}`,
    quick_hint: "隨時拖放或貼上照片；一次補記多餐請用「批次上傳」。",
    move_to_batch: "改用批次上傳拆成多餐", photo_cap_meal: (n) => `同一餐最多 ${n} 張照片。`,
    batch_title: "批次上傳", batch_lede: "一次選多張餐點照片，系統會依每張照片的拍攝時間（EXIF）自動歸類到對應日期與餐別。",
    batch_mode_group: "批次上傳類型", batch_mode_photo: "餐點照片", batch_mode_label: "營養標示",
    batch_add: "選擇多張照片（最多 20 張）", batch_add_label: "選擇多張營養標示（最多 20 張）",
    batch_need: "請先選擇至少一張照片。", batch_fallback_label: "無拍攝時間照片的預設日期與時間",
    batch_summary: (n, days, missing) => `共 ${n} 張照片 · 橫跨 ${days} 天${missing ? ` · ${missing} 張無拍攝時間，將套用下方預設值` : ""}`,
    batch_analyze_empty: "開始批次分析",
    remove_photo: "移除照片", remove_photos: "移除全部照片",
    add_more: "再加幾張", no_time: "無時間", analyze_n: (n) => `批次分析 ${n} 餐`, uploading: (i, n) => `上傳中 ${i} / ${n}…`,
    merge_hint: (n) => `共 ${n} 張照片，會合併分析成同一餐。`,
    share_label: "分食人數（聚餐用）", share_solo: "自己吃", share_n: (n) => `${n}人`, share_custom: "自訂", share_custom_aria: "分食人數",
    share_note_ph: "例如：我多吃魚和青菜、沒吃飯、另外喝了一杯茶…", shared_tag: (n) => `${n}人分`,
    merge_cta: "合併為聚餐", merge_title: "勾選要合併的餐點",
    merge_count: (n, p) => (p ? `已選 ${n} 筆 · ${p} 張照片` : `已選 ${n} 筆`),
    merge_go: "合併並重新分析", merge_done: "已合併，正在重新分析",
    merge_too_many: (max) => `同一餐最多合併 ${max} 張照片。`,
    merge_note_label: "補充說明（選填）",
    analyze_photos: (n) => `分析這一餐（${n} 張照片）`, analyze_shared: (s) => `分析聚餐（${s}人分）`,
    analyze_shared_photos: (s, n) => `分析聚餐（${s}人分 · ${n} 張）`,
    batch_done: (n, d) => (d > 1 ? `已新增 ${n} 餐，橫跨 ${d} 天` : `已新增 ${n} 餐`),
    batch_failed: (n) => `有 ${n} 張照片上傳失敗，還留在這裡，可以再試一次。`, batch_cap: (n) => `一次最多 ${n} 張照片。`,
    mode_group: "記錄方式", types_group: "餐別", range_group: "趨勢天數",
    mode_photo: "拍照", mode_label: "營養標示", mode_text: "文字描述", describe_label: "你吃了什麼？",
    describe_ph: "一碗牛肉麵、一份燙青菜、一杯大杯半糖珍奶…", need_text: "請先描述你吃了什麼。",
    note_label: "照片看不出來的補充", note_ph: "飯只吃一半、茶無糖、用奶油煎…",
    time_label: "時間", analyze: "分析這一餐", need_input: "請先加入照片或描述這一餐。",
    log_for_day: (d) => `目前將記錄在 ${d}`, use_today: "改為今天",
    breakfast: "早餐", lunch: "午餐", dinner: "晚餐", snack: "點心",
    meals_title: "今日餐點", meals_today_title: "今日餐點", meals_past_title: "當日餐點",
    empty_title: "還沒有紀錄", empty_body: "拍下你的餐點，數字就會出現在這裡。",
    analyzing: "正在看你的餐點…", analyzing_text: "正在計算營養…", writing_advice: "正在寫給你的建議…",
    failed: "這一餐分析失敗", retry: "再試一次", not_food: "沒有找到食物",
    err_timeout: "AI 回應逾時。", err_interrupted: "分析途中伺服器重新啟動了。",
    err_cli: "伺服器上找不到 AI CLI。", err_net: "連不上伺服器，請確認 Tailscale 後再試。",
    item: "品項", advice: "給你的建議", guess: "估算信心", low: "低", medium: "中", high: "高",
    correct: "請 AI 修正", correct_ph: "哪裡不對？例如：是兩顆蛋、飯是糙米", reanalyze: "重新分析", cancel: "取消",
    photo_date: (d, tm) => `已改用照片的拍攝時間：${d} ${tm}`,
    del: "刪除", deleted: "已移除餐點", undo: "復原", your_note: "你的備註",
    coach_title: "教練看今天", coach_lede: "對照你的目標看完整的一天，並建議下一餐怎麼吃。",
    coach_cta: "幫我看今天", coach_again: "重新檢視", coach_busy: "正在看你今天吃的…", coach_need: "先記錄一餐，再請教練檢視。",
    wins: "做得好的", fixes: "可以調整的", next_meal: "下一餐",
    trends_title: "趨勢", d7: "7 天", d14: "14 天", d30: "30 天",
    avg_kcal: "平均熱量", avg_protein: "平均蛋白質", days_logged: "有紀錄天數", meals_logged: "餐點紀錄",
    avg_note: (n) => `平均以有紀錄的 ${n} 天計算。點擊任一長條或列即可查看當天。`,
    n_meals: (n) => `${n} 餐`, per_day: "/天", target: "目標",
    no_trend: "這段期間還沒有餐點紀錄。", as_table: "以表格顯示", date: "日期", meals_n: "餐數",
    pct_target: (p) => `目標的 ${p}%`, not_logged: "未記錄", open_day: "查看當天",
    weight_trend: "體重趨勢", weight_recent: "近期體重",
    me_title: "關於你", me_lede: "每日目標與建議都依這些資料計算，資料只存在你自己的電腦。",
    f_sex: "性別", male: "男", female: "女", f_birth: "出生年", f_height: "身高 (cm)", f_weight: "體重 (kg)",
    f_fat: "體脂率 %（選填）", f_activity: "活動量", f_goal: "目標",
    sedentary: "久坐為主", light: "輕度：每週運動 1 到 3 天", moderate: "中度：每週運動 3 到 5 天", active: "高度：幾乎每天高強度訓練",
    lose: "減脂", maintain: "維持", gain: "增肌",
    f_conditions: "健康狀況", f_conditions_ph: "高血壓、糖尿病前期、痛風、腎臟問題…",
    f_prefs: "飲食偏好與過敏", f_prefs_ph: "素食、乳糖不耐、午餐外食…",
    save: "儲存", saved: "已儲存，目標已更新。", fix_fields: "請檢查上方標示的欄位。",
    err_required: "必填", err_range: (lo, hi) => `請輸入 ${lo}–${hi}`, err_choose: "請選擇一項",
    targets_title: "你的每日目標", targets_empty: "填好表單後，每日熱量與三大營養素目標會顯示在這裡。",
    bmr: "基礎代謝 (BMR)", tdee: "每日消耗 (TDEE)", bmi: "BMI", age: "年齡",
    targets_fine: "以標準公式估算（Mifflin-St Jeor，有體脂率時用 Katch-McArdle）。這是起點，不是處方。",
    again: "再記一次", again_done: "已加到今天", edit: "編輯", edit_hint: "改重量，該品項的數字會跟著等比例調整。",
    edit_remove: (n) => `移除${n}`, edit_keep_one: "至少保留一個品項，或直接刪除這一餐。", edit_bad: "請檢查重量、日期與時間。",
    edit_saved: "已更新餐點", edited: "已手動調整", fav_add: "加入常吃", fav_on: "常吃",
    favs_title: "常吃的", favs_lede: "點一下，就用下方的日期與時間記錄，不用等分析。",
    fav_cat_group: "常吃分類", fav_all: "全部", fav_breakfast: "早餐", fav_main: "正餐", fav_snack: "點心", fav_drink: "飲料",
    fav_logged: (n) => `已新增${n}`, fav_remove: (n) => `從常吃移除${n}`, fav_removed: "已從常吃移除",
    label_photo: "拍下營養標示", label_note: "你吃了多少？",
    label_ph: "整包、半包、5 份裡的 2 份…", analyze_label: "讀取標示", analyzing_label: "正在讀營養標示…", need_label: "請先加入營養標示的照片。",
    next_title: "下一餐吃什麼？", next_lede: "依今天剩下的額度給你三個選擇。",
    next_left: (k, c, p, f) => `今天還剩：${k} 大卡 · 碳水 ${c} g · 蛋白質 ${p} g · 脂肪 ${f} g`,
    next_note_label: "你在哪裡或想吃什麼（選填）",
    next_ph: "例如：在超商附近、想吃熱的", next_menu: "加一張菜單照片", next_menu_on: "已加入菜單照片。", next_menu_x: "移除",
    next_cta: "給我建議", next_again: "再建議一次", next_busy: "正在想…", next_stale: "這是上一餐之前的建議，可以再問一次。",
    week_title: "教練看這一週", week_lede: "找出最近 7 天裡單看一天看不出來的規律，並給下週一個調整。",
    week_cta: "幫我看這一週", week_busy: "正在看你這一週吃的…", week_need: "這週先記錄幾餐，再請教練檢視。", patterns: "規律", one_change: "下週調整一件事",
    weight_title: "體重檢查", weight_lede: "偶爾記一下體重，就能用實際趨勢檢查你的熱量目標。",
    weight_today: "今天的體重 (kg)", weight_log: "記錄", weight_logged: "已記錄體重",
    wc_need: (n, need, days) => `目前有 ${n} 筆，需要 ${need} 筆。累積 ${need} 筆且橫跨 ${days} 天後，就能判讀趨勢。`,
    wc_trend: (a, b, r) => `${a} → ${b} kg，每週約 ${r} kg。`, wc_on_track: "符合你的目標，熱量目標不用動。",
    wc_down: (d, n, aim) => `依你的目標，每週應約 ${aim} kg。把熱量目標降 ${d} 大卡到 ${n}，比較能達到。`,
    wc_up: (d, n, aim) => `依你的目標，每週應約 ${aim} kg。把熱量目標加 ${d} 大卡到 ${n}，比較能達到。`,
    wc_over: (avg, tg) => `有紀錄的日子平均吃 ${avg} 大卡，高於目標 ${tg}。目標本身沒問題，先吃得更接近目標。`,
    wc_under: (avg, tg) => `有紀錄的日子平均吃 ${avg} 大卡，低於目標 ${tg}。先吃到目標，再考慮調整。`,
    wc_diary: (n, days) => `這和你的目標有落差，但這 ${days} 天裡只有 ${n} 天有飲食紀錄，還分不出是目標還是實際吃的造成的。多記幾天就能判斷。`,
    wc_apply: "採用新目標", wc_applied: "已更新目標", adjusted: (d) => `已依體重趨勢調整 ${d} 大卡。`, adjust_reset: "回到公式值",
  },
};

const MACROS = [["carbs_g", "carbs"], ["protein_g", "protein"], ["fat_g", "fat"]];
const TYPES = ["breakfast", "lunch", "dinner", "snack"];
const ICON = {
  chev: '<svg class="meal__chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
  check: '<svg class="ico ico--sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 13l4 4L19 7"/></svg>',
  x: '<svg class="ico ico--sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
  star: '<svg class="ico ico--sm" viewBox="0 0 24 24" aria-hidden="true"><path d="m12 3.5 2.7 5.5 6 .9-4.3 4.2 1 6-5.4-2.8-5.4 2.8 1-6-4.3-4.2 6-.9z"/></svg>',
  starFill: '<svg class="ico ico--sm ico--fill" viewBox="0 0 24 24" aria-hidden="true"><path d="m12 3.5 2.7 5.5 6 .9-4.3 4.2 1 6-5.4-2.8-5.4 2.8 1-6-4.3-4.2 6-.9z"/></svg>',
  sun: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M2.5 12H5M19 12h2.5M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>',
  moon: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a6.8 6.8 0 0 0 11 11z"/></svg>',
  plate: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/></svg>',
  coffee: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M16 11h1.5a2.5 2.5 0 0 1 0 5H16"/><path d="M8 3c-.8 1 .8 2 0 3.5M12 3c-.8 1 .8 2 0 3.5"/></svg>',
  tea: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 8h12l-1.5 13h-9z"/><path d="M5 8h14"/><path d="M13 8l2-5h3"/><path d="M7 13h10"/></svg>',
  shake: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 7h8l-1 13H9z"/><path d="M7 7h10l-1-3H8z"/><path d="M10 12h4"/></svg>',
  fruit: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7c3.5 0 6 2.8 6 6.5S15.2 20 12 20s-6-2.8-6-6.5S8.5 7 12 7z"/><path d="M12 7c0-2 1.2-3.5 3-4"/></svg>',
  bowl: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16a8 8 0 0 1-16 0z"/><path d="M8 20h8"/><path d="M9 8.5c0-1.2 1-1.8 1-3M14 8.5c0-1.2 1-1.8 1-3"/></svg>',
};

// Photo-less meals get a semantic icon when the note or AI title matches.
const ICON_RULES = [
  [/拿鐵|latte|美式|americano|咖啡|coffee|espresso|卡布|cappuccino/i, "coffee"],
  [/乳清|whey|protein shake|高蛋白|奶昔|shake|smoothie|果昔/i, "shake"],
  [/豆漿|soy ?milk|茶|tea|抹茶|matcha|牛奶|鮮奶|milk/i, "tea"],
  [/香蕉|banana|蘋果|apple|芭樂|木瓜|橘子|莓|berry|水果|fruit/i, "fruit"],
  [/燕麥|oats|oatmeal|沙拉|salad|優格|yogurt|粥|湯|soup|bowl/i, "bowl"],
];
const FAV_CATS = ["breakfast", "main", "snack", "drink"];
const DRINK_RE = /拿鐵|latte|美式|americano|咖啡|coffee|espresso|卡布|cappuccino|乳清|whey|protein shake|高蛋白|奶昔|shake|smoothie|果昔|豆漿|soy ?milk|茶|tea|抹茶|matcha|牛奶|鮮奶|milk|果汁|juice|可樂|汽水|氣泡水|飲料|drink/i;
function favCategory(m) {
  const text = [m.note, L(m.result, "title"), m.result?.title_zh, m.result?.title_en].filter(Boolean).join(" ");
  if (DRINK_RE.test(text)) return "drink";
  if (m.meal_type === "breakfast") return "breakfast";
  if (m.meal_type === "lunch" || m.meal_type === "dinner") return "main";
  return "snack";
}

function mealIcon(m) {
  const text = [m.note, L(m.result, "title"), m.result?.title_zh, m.result?.title_en].filter(Boolean).join(" ");
  const hit = ICON_RULES.find(([re]) => re.test(text));
  return ICON[hit ? hit[1] : "plate"];
}

const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } },
};

const pad = (n) => String(n).padStart(2, "0");
const dayStr = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const parseDay = (s) => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
const shiftDay = (s, n) => { const d = parseDay(s); d.setDate(d.getDate() + n); return dayStr(d); };
const today = () => dayStr(new Date());
const nowTime = () => { const d = new Date(); return `${pad(d.getHours())}:${pad(d.getMinutes())}`; };

const state = {
  lang: store.get("dietcoach.lang") || ((navigator.language || "").toLowerCase().startsWith("zh") ? "zh" : "en"),
  theme: store.get("dietcoach.theme") || "auto",
  view: "today", day: today(), data: null, profile: null, targets: null,
  range: 14, trend: null, open: new Set(), fixing: new Set(), editing: new Set(), hidden: new Set(),
  merging: false, mergeIds: new Set(), mergeShare: 2, mergeCustom: false, mergeNote: "",
  favs: [], favCat: "all", favsOpen: false, composerOpen: false, suggest: { note: "", file: null }, week: null, weekTimer: null, weight: null,
  photos: [], sharedBy: 1, shareCustom: false,
  batchPhotos: [], batchMode: "photo",
  logMode: ["text", "label"].includes(store.get("dietcoach.mode")) ? store.get("dietcoach.mode") : "photo", mealType: null, typeTouched: false, form: { sex: null, goal: null },
  lightbox: { urls: [], idx: 0, cap: "" },
  seen: new Map(), shownKcal: 0, pollTimer: null, toastTimer: null,
};

const $ = (id) => document.getElementById(id);
const t = (key, ...args) => { const v = STR[state.lang][key]; return typeof v === "function" ? v(...args) : v ?? key; };
const L = (obj, key) => (obj && (obj[`${key}_${state.lang}`] || obj[`${key}_en`] || obj[`${key}_zh`])) || "";
const locale = () => (state.lang === "zh" ? "zh-TW" : "en-US");
const fmt = (n, digits = 0) => Number(n || 0).toLocaleString("en-US", { maximumFractionDigits: digits });
const signed = (n, digits = 0) => `${n > 0 ? "+" : n < 0 ? "−" : ""}${fmt(Math.abs(n), digits)}`;
const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const isDark = () => state.theme === "dark" || (state.theme === "auto" && matchMedia("(prefers-color-scheme: dark)").matches);

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "html") el.innerHTML = v; // static icon markup only, never user or AI text
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "style") el.style.cssText = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) el.append(kid);
  return el;
}

async function api(path, opts = {}) {
  let res;
  try {
    res = await fetch(path, opts.json ? { method: opts.method || "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(opts.json) } : opts);
  } catch { throw new Error(t("err_net")); }
  if (res.status === 204) return null;
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof body.detail === "string" ? body.detail : `HTTP ${res.status}`);
  return body;
}

function toast(msg, action) {
  const el = $("toast");
  clearTimeout(state.toastTimer);
  el.replaceChildren(msg, action ? h("button", { type: "button", onclick: () => { el.hidden = true; action.run(); } }, action.label) : "");
  el.hidden = false;
  state.toastTimer = setTimeout(() => { el.hidden = true; }, action ? 5200 : 2800);
}

function celebrate(anchor) {
  const mark = $("mark");
  mark.classList.remove("is-happy"); void mark.offsetWidth; mark.classList.add("is-happy");
  if (!anchor || reduced()) return;
  const star = h("span", { class: "star" });
  anchor.append(star);
  star.addEventListener("animationend", () => star.remove());
}

function countTo(el, from, to) {
  if (reduced() || from === to) { el.textContent = fmt(to); return; }
  const start = performance.now(), dur = 900;
  const step = (now) => {
    const p = Math.min((now - start) / dur, 1), e = 1 - Math.pow(1 - p, 4);
    el.textContent = fmt(Math.round(from + (to - from) * e));
    if (p < 1) requestAnimationFrame(step);
    else { el.classList.remove("is-done"); void el.offsetWidth; el.classList.add("is-done"); }
  };
  requestAnimationFrame(step);
}

function errText(code) {
  if (!code) return "";
  if (code === "timeout") return t("err_timeout");
  if (code === "interrupted") return t("err_interrupted");
  if (code.includes("CLI not found")) return t("err_cli");
  return code;
}

// ------------------------------------------------------------------ theme
function applyTheme() {
  if (state.theme === "auto") delete document.documentElement.dataset.theme;
  else document.documentElement.dataset.theme = state.theme;
  const dark = isDark();
  const btn = $("theme");
  btn.innerHTML = dark ? ICON.sun : ICON.moon;
  const lbl = t(dark ? "theme_light" : "theme_dark");
  btn.setAttribute("aria-label", lbl);
  btn.title = lbl;
  document.querySelectorAll('meta[name="theme-color"]').forEach((m) => {
    if (!m.media || (dark && m.media.includes("dark")) || (!dark && m.media.includes("light")))
      m.content = dark ? "#18191e" : "#f8f5e9";
  });
}

// --------------------------------------------------------------- lightbox
function syncLightbox() {
  const { urls, idx, cap } = state.lightbox;
  $("lightbox-img").src = urls[idx] || "";
  $("lightbox-img").alt = cap || "";
  $("lightbox-cap").textContent = cap || "";
  $("lightbox-cap").hidden = !cap;
  const multi = urls.length > 1;
  $("lightbox-nav").hidden = !multi;
  if (multi) {
    $("lightbox-count").textContent = `${idx + 1} / ${urls.length}`;
    $("lightbox-prev").disabled = idx <= 0;
    $("lightbox-next").disabled = idx >= urls.length - 1;
    $("lightbox-prev").setAttribute("aria-label", t("prev_photo"));
    $("lightbox-next").setAttribute("aria-label", t("next_photo"));
  }
}

function openLightbox(urls, idx = 0, caption = "") {
  const list = Array.isArray(urls) ? urls : [urls];
  state.lightbox = { urls: list, idx: Math.max(0, Math.min(idx, list.length - 1)), cap: caption };
  $("lightbox-close").setAttribute("aria-label", t("close"));
  syncLightbox();
  $("lightbox").showModal();
}

function stepLightbox(delta) {
  const { urls, idx } = state.lightbox;
  const next = idx + delta;
  if (next < 0 || next >= urls.length) return;
  state.lightbox.idx = next;
  syncLightbox();
}

// ------------------------------------------------------------------ today
function shortDayLabel(day) {
  if (day === today()) return t("today");
  if (day === shiftDay(today(), -1)) return t("yesterday");
  return parseDay(day).toLocaleDateString(locale(), { month: "short", day: "numeric" });
}

function dayTitle() {
  const d = parseDay(state.day);
  const long = d.toLocaleDateString(locale(), { weekday: "long", month: "short", day: "numeric" });
  const rel = state.day === today() ? t("today") : state.day === shiftDay(today(), -1) ? t("yesterday") : null;
  $("day-title").replaceChildren(rel || long, rel ? h("small", null, long) : "");
  const isToday = state.day >= today();
  $("day-next").disabled = isToday;
  $("day-today").hidden = isToday;
  $("day-today").disabled = isToday;
  $("day-today").setAttribute("aria-label", t("jump_today")); $("day-today").title = t("jump_today");
  $("day-prev").setAttribute("aria-label", t("prev_day"));
  $("day-next").setAttribute("aria-label", t("next_day"));
  $("day-pick").value = state.day; $("day-pick").max = today();
  $("day-pick").setAttribute("aria-label", t("choose_date"));
  $("meals-h").textContent = t(state.day === today() ? "meals_today_title" : "meals_past_title");
  renderQuickLog();
}

function meter(cls, name, value, target, unit, warnOver = false) {
  const scale = target ? Math.max(target * 1.25, value) : 0;
  let delta = null;
  if (target) {
    const diff = target - value;
    delta = h("span", { class: `meter__delta${diff < 0 && warnOver ? " is-over" : ""}` },
      diff >= 0 ? t("macro_left", fmt(diff)) : t("macro_over", fmt(-diff)));
  }
  return h("div", { class: `meter ${cls}` },
    h("div", { class: "meter__head" },
      h("span", { class: "meter__name" }, h("i", { class: "dot", "aria-hidden": "true" }), name),
      h("span", { class: "meter__val num" }, h("b", null, fmt(value)), target ? ` / ${fmt(target)} ${unit}` : ` ${unit}`, delta)),
    target ? h("div", { class: "meter__track", role: "img", "aria-label": `${name} ${fmt(value)} / ${fmt(target)} ${unit}` },
      h("i", { class: "meter__fill", style: `--p:${(value / scale).toFixed(4)}` }),
      h("i", { class: "meter__goal", style: `--g:${((target / scale) * 100).toFixed(2)}%` })) : null);
}

function renderEnergy() {
  const { totals, targets } = state.data;
  const box = $("energy");
  const num = h("span", { class: "energy__num" }, fmt(state.shownKcal));
  const kcal = Math.round(totals.kcal);
  let sub = null;
  if (targets) {
    const diff = targets.kcal - kcal;
    sub = h("p", { class: "energy__sub" }, t("of_target", fmt(targets.kcal)), " · ",
      h("b", null, diff >= 0 ? t("left", fmt(diff)) : t("over", fmt(-diff))));
  }
  box.replaceChildren(...[
    h("h2", { class: "sr-only" }, t("energy")),
    h("div", { class: "energy__figure" }, num, h("span", { class: "energy__unit" }, `${t("kcal")} ${t("eaten")}`)),
    sub,
    targets ? h("div", { class: "meter meter--kcal c-energy" },
      h("div", { class: "meter__track", role: "img", "aria-label": `${t("energy")} ${fmt(kcal)} / ${fmt(targets.kcal)} ${t("kcal")}` },
        h("i", { class: "meter__fill", style: `--p:${(kcal / Math.max(targets.kcal * 1.25, kcal)).toFixed(4)}` }),
        h("i", { class: "meter__goal", style: `--g:${((targets.kcal / Math.max(targets.kcal * 1.25, kcal)) * 100).toFixed(2)}%` }))) : null,
    h("div", { class: "meters" }, MACROS.map(([key, name]) =>
      meter(`c-${name}`, t(name), Math.round(totals[key]), targets ? targets[key] : null, "g", name === "fat"))),
    targets ? null : h("p", { class: "nudge" }, t("nudge"), h("a", { class: "btn btn--soft btn--sm", href: "#me" }, t("nudge_cta")))].filter(Boolean));
  countTo(num, state.shownKcal, kcal);
  state.shownKcal = kcal;
}

function macroLine(m) {
  return h("div", { class: "meal__macros num" }, MACROS.map(([key, name]) =>
    h("span", { class: `c-${name}` }, h("i", { class: "dot", "aria-hidden": "true" }), `${t(name)} ${fmt(m[key])}g`)));
}

function thumb(m, { showCount = false } = {}) {
  const img = m.thumb_url
    ? h("img", { class: `meal__thumb t-${m.meal_type}`, src: m.thumb_url, alt: "", loading: "lazy" })
    : h("span", { class: `meal__thumb t-${m.meal_type}`, html: mealIcon(m) });
  const n = (m.photo_urls || []).length;
  if (!showCount || n < 2) return img;
  return h("span", { class: "meal__thumbwrap" }, img, h("span", { class: "meal__count num", "aria-hidden": "true" }, String(n)));
}

function mealMeta(m) {
  return [m.eaten_at.slice(11, 16), t(m.meal_type), m.shared_by > 1 ? t("shared_tag", m.shared_by) : ""].filter(Boolean).join(" · ");
}

function fixBox(m) {
  const ta = h("textarea", { rows: 2, maxlength: 600, placeholder: t("correct_ph"), "aria-label": t("correct") });
  const go = h("button", { class: "btn btn--sm", type: "button", onclick: async () => {
    if (!ta.value.trim()) { ta.classList.add("is-invalid"); ta.setAttribute("aria-invalid", "true"); ta.focus(); return; }
    go.classList.add("is-loading"); go.disabled = true;
    await reanalyze(m.id, ta.value.trim());
  } }, t("reanalyze"));
  ta.addEventListener("input", () => { ta.classList.remove("is-invalid"); ta.removeAttribute("aria-invalid"); });
  queueMicrotask(() => { ta.focus(); ta.scrollIntoView({ block: "nearest", behavior: reduced() ? "auto" : "smooth" }); });
  return h("div", { class: "fix" }, ta, h("div", { class: "meal__actions" }, go,
    h("button", { class: "btn btn--outline btn--sm", type: "button", onclick: () => { state.fixing.delete(m.id); renderMeals(); } }, t("cancel"))));
}

// Hand edits: time, meal type, and each item's weight (its numbers scale on the server).
function editBox(m) {
  let type = m.meal_type;
  const date = h("input", { type: "date", value: m.day, max: today() });
  const time = h("input", { type: "time", value: m.eaten_at.slice(11, 16) });
  // A time later than now on today can't have happened yet: it means last night, so roll the date back.
  let dateTouched = false;
  date.addEventListener("input", () => { dateTouched = true; date.classList.remove("is-invalid"); date.removeAttribute("aria-invalid"); });
  time.addEventListener("change", () => {
    time.classList.remove("is-invalid"); time.removeAttribute("aria-invalid");
    if (dateTouched || !time.value) return;
    date.value = m.day === today() && time.value > nowTime() ? shiftDay(m.day, -1) : m.day;
  });
  const chips = h("div", { class: "chips", role: "group", "aria-label": t("types_group") });
  const drawChips = () => chips.replaceChildren(...TYPES.map((x) => h("button", { class: "chip", type: "button", "aria-pressed": String(x === type),
    onclick: () => { type = x; drawChips(); } }, t(x))));
  drawChips();
  const err = h("p", { class: "formerr", role: "alert", hidden: true });
  const fail = (msg) => { err.textContent = msg; err.hidden = false; };
  const rows = (m.result.is_food ? m.result.items : []).map((it, index) => {
    const r = { it, index, gone: false };
    r.input = h("input", { type: "number", inputmode: "decimal", min: 1, max: 20000, step: "any", value: it.grams || "", "aria-label": `${L(it, "name")} (g)` });
    r.input.addEventListener("input", () => { r.input.classList.remove("is-invalid"); r.input.removeAttribute("aria-invalid"); });
    r.row = h("div", { class: "edit__row" }, h("span", { class: "edit__name" }, L(it, "name")), r.input, h("span", { class: "edit__unit" }, "g"),
      h("button", { class: "edit__x", type: "button", "aria-label": t("edit_remove", L(it, "name")), onclick: () => {
        if (rows.filter((x) => !x.gone).length < 2) { fail(t("edit_keep_one")); return; }
        r.gone = true; r.row.remove(); err.hidden = true;
      } }, h("span", { html: ICON.x })));
    return r;
  });
  const save = h("button", { class: "btn btn--sm", type: "button", onclick: async () => {
    const kept = rows.filter((r) => !r.gone), body = {};
    let firstBad = null;
    const dateBad = !date.value || date.value > today();
    date.classList.toggle("is-invalid", dateBad); dateBad ? date.setAttribute("aria-invalid", "true") : date.removeAttribute("aria-invalid");
    if (dateBad && !firstBad) firstBad = date;
    const timeBad = !time.value;
    time.classList.toggle("is-invalid", timeBad); timeBad ? time.setAttribute("aria-invalid", "true") : time.removeAttribute("aria-invalid");
    if (timeBad && !firstBad) firstBad = time;
    for (const r of kept) {
      const raw = r.input.value.trim(), ok = raw === "" ? !r.it.grams : Number(raw) > 0 && Number(raw) <= 20000;
      r.input.classList.toggle("is-invalid", !ok);
      !ok ? r.input.setAttribute("aria-invalid", "true") : r.input.removeAttribute("aria-invalid");
      if (!ok && !firstBad) firstBad = r.input;
    }
    if (firstBad) { fail(t("edit_bad")); firstBad.focus(); return; }
    if (`${date.value}T${time.value}` !== m.eaten_at.slice(0, 16)) body.eaten_at = `${date.value}T${time.value}`;
    if (type !== m.meal_type) body.meal_type = type;
    if (kept.length !== rows.length || kept.some((r) => Number(r.input.value || 0) !== r.it.grams))
      body.items = kept.map((r) => ({ index: r.index, grams: Number(r.input.value || 0) }));
    save.classList.add("is-loading"); save.disabled = true;
    try { if (Object.keys(body).length) { await api(`/api/meals/${m.id}`, { method: "PATCH", json: body }); toast(t("edit_saved")); } }
    catch (e) { fail(e.message); save.classList.remove("is-loading"); save.disabled = false; return; }
    state.editing.delete(m.id);
    if (body.eaten_at && date.value !== state.day) { goDay(date.value); state.open.add(m.id); }
    else loadDay({ quiet: true });
    loadFavs();
  } }, t("save"));
  const box = h("div", { class: "edit" },
    h("div", { class: "when" },
      h("label", { class: "field" }, h("span", { class: "field__label" }, t("date_label")), date),
      h("label", { class: "field" }, h("span", { class: "field__label" }, t("time_label")), time)),
    chips,
    rows.length ? h("div", { class: "edit__items" }, h("p", { class: "lede" }, t("edit_hint")), rows.map((r) => r.row)) : null,
    err,
    h("div", { class: "meal__actions" }, save,
      h("button", { class: "btn btn--outline btn--sm", type: "button", onclick: () => { state.editing.delete(m.id); renderMeals(); } }, t("cancel"))));
  queueMicrotask(() => box.scrollIntoView({ block: "nearest", behavior: reduced() ? "auto" : "smooth" }));
  return box;
}

function mealActions(m) {
  if (state.fixing.has(m.id)) return fixBox(m);
  if (state.editing.has(m.id)) return editBox(m);
  const food = m.result.is_food;
  const soft = (label, run, extra) => h("button", { class: "btn btn--soft btn--sm", type: "button", onclick: run, ...extra }, label);
  const favBtn = food ? h("button", { class: "btn btn--soft btn--sm", type: "button", "aria-pressed": String(m.favorite), onclick: () => toggleFav(m) },
    h("span", { html: m.favorite ? ICON.starFill : ICON.star }), t(m.favorite ? "fav_on" : "fav_add")) : null;
  return h("div", { class: "meal__actions" },
    food ? soft(t("again"), (e) => logAgain(m, e.currentTarget)) : null,
    soft(t("edit"), () => { state.editing.add(m.id); renderMeals(); }),
    m.result.pending ? null : soft(t("correct"), () => { state.fixing.add(m.id); renderMeals(); }),
    favBtn,
    h("button", { class: "btn btn--outline btn--danger btn--sm", type: "button", onclick: () => removeMeal(m) }, t("del")));
}

function mealCard(m) {
  if (m.status === "analyzing") {
    return h("article", { class: "card meal meal--busy", "aria-busy": "true" },
      h("div", { class: "meal__head" }, thumb(m, { showCount: true }),
        h("div", null, h("div", { class: "busy" }, h("i", { class: "spin" }), t(m.kind === "label" ? "analyzing_label" : m.thumb_url ? "analyzing" : "analyzing_text")),
          h("div", { class: "skel" }), h("div", { class: "skel" })),
        h("div", { class: "meal__meta" }, mealMeta(m))));
  }
  if (m.status === "error") {
    return h("article", { class: "card meal meal--error" },
      h("div", { class: "meal__head" }, thumb(m, { showCount: true }),
        h("div", null, h("h3", { class: "meal__title" }, t("failed")), h("div", { class: "meal__meta" }, errText(m.error) || mealMeta(m))),
        h("span")),
      h("div", { class: "meal__body" }, h("div", { class: "meal__actions" },
        h("button", { class: "btn btn--sm", type: "button", onclick: (e) => { e.currentTarget.classList.add("is-loading"); reanalyze(m.id, ""); } }, t("retry")),
        h("button", { class: "btn btn--outline btn--danger btn--sm", type: "button", onclick: () => removeMeal(m) }, t("del")))));
  }
  const r = m.result, picking = state.merging, picked = picking && state.mergeIds.has(m.id);
  const open = !picking && state.open.has(m.id), bodyId = `meal-${m.id}`;
  const title = r.is_food ? L(r, "title") : t("not_food");
  const head = h("button", {
    class: `meal__head${picking ? " is-pick" : ""}`, type: "button",
    ...(picking ? { "aria-pressed": String(picked) } : { "aria-expanded": String(open), "aria-controls": bodyId }),
    onclick: () => {
      if (picking) {
        picked ? state.mergeIds.delete(m.id) : state.mergeIds.add(m.id);
        renderMergeBar(); renderMeals();
        return;
      }
      open ? state.open.delete(m.id) : state.open.add(m.id);
      if (open) { state.fixing.delete(m.id); state.editing.delete(m.id); }
      renderMeals();
    },
  },
    picking ? h("span", { class: "meal__check", html: picked ? ICON.check : "" }) : null,
    thumb(m, { showCount: true }),
    h("div", null, h("h3", { class: "meal__title" }, title),
      h("div", { class: "meal__meta" }, mealMeta(m)), r.is_food ? macroLine(m) : null),
    h("div", { class: "meal__kcal", "data-kcal": m.id }, r.is_food ? [h("b", null, fmt(m.kcal)), h("small", null, t("kcal"))] : null, picking ? null : h("span", { html: ICON.chev })));
  const card = h("article", { class: `card meal${open ? " is-open" : ""}${picked ? " is-picked" : ""}` }, head);
  if (!open) return card;
  const body = h("div", { class: "meal__body", id: bodyId });
  const photos = m.photo_urls && m.photo_urls.length ? m.photo_urls : (m.photo_url ? [m.photo_url] : []);
  if (photos.length === 1) {
    body.append(h("button", { class: "meal__photo-btn", type: "button", "aria-label": `${t("zoom_photo")}: ${title}`, onclick: () => openLightbox(photos, 0, title) },
      h("img", { class: "meal__photo", src: photos[0], alt: title, loading: "lazy" })));
  } else if (photos.length > 1) {
    const thumbs = m.thumb_urls && m.thumb_urls.length === photos.length ? m.thumb_urls : photos;
    body.append(h("div", { class: `meal__gallery${photos.length >= 3 ? " is-many" : ""}` },
      photos.map((url, idx) => h("button", { class: "meal__photo-btn", type: "button", "aria-label": `${t("zoom_photo")} ${idx + 1}/${photos.length}: ${title}`,
        onclick: () => openLightbox(photos, idx, title) },
        h("img", { class: "meal__photo", src: thumbs[idx], alt: `${title} (${idx + 1})`, loading: "lazy" })))));
  }
  if (m.note) body.append(h("p", { class: "meal__note" }, `${t("your_note")}: ${m.note}`));
  if (r.is_food) {
    body.append(h("ul", { class: "dishes", "aria-label": t("item") }, r.items.map((it) => {
      const sub = [L(it, "portion"), it.grams ? `${fmt(it.grams)}g` : ""].filter(Boolean).join(" · ");
      return h("li", { class: "dish" },
        h("div", { class: "dish__top" },
          h("span", { class: "dish__name" }, L(it, "name")),
          h("span", { class: "dish__kcal num" }, fmt(it.kcal), h("small", null, t("kcal")))),
        h("div", { class: "dish__sub" },
          sub ? h("span", null, sub) : null,
          h("span", { class: "dish__macros num" }, MACROS.map(([key, name]) =>
            h("span", { class: `c-${name}` }, h("i", { class: "dot", "aria-hidden": "true" }), `${t(`${name}_s`)} ${fmt(it[key], 1)}g`)))));
    })));
    if (r.pending) body.append(h("div", { class: "advice", "aria-busy": "true" }, h("h3", null, t("advice")),
      h("div", { class: "busy" }, h("i", { class: "spin" }), t("writing_advice"))));
    else if (L(r, "advice")) body.append(h("div", { class: "advice" }, h("h3", null, t("advice")), h("p", null, L(r, "advice"))));
  }
  body.append(h("p", { class: "guess" }, h("b", null, `${t("guess")}: ${t(r.confidence)}`), L(r, "assumptions") ? ` · ${L(r, "assumptions")}` : "", r.edited ? ` · ${t("edited")}` : ""));
  body.append(mealActions(m));
  card.append(body);
  return card;
}

function renderMergeBar() {
  const btn = $("meals-merge"), bar = $("mergebar");
  const meals = state.data ? state.data.meals.filter((m) => !state.hidden.has(m.id) && m.status === "done") : [];
  const canMerge = meals.length >= 2;
  if (!canMerge && state.merging) { state.merging = false; state.mergeIds.clear(); }
  btn.hidden = !canMerge;
  btn.textContent = t(state.merging ? "cancel" : "merge_cta");
  bar.hidden = !state.merging;
  if (!state.merging) { delete bar.dataset.sig; return; }
  const picked = meals.filter((m) => state.mergeIds.has(m.id));
  const photoCount = picked.reduce((a, m) => a + (m.photo_urls ? m.photo_urls.length : m.photo_url ? 1 : 0), 0);
  const overPhotos = photoCount > MAX_MEAL_PHOTOS;
  const presets = [1, 2, 3, 4];
  const isCustom = state.mergeCustom || !presets.includes(state.mergeShare);
  const mergeSig = JSON.stringify([picked.map((m) => m.id), photoCount, state.mergeShare, isCustom, state.lang]);
  if (bar.dataset.sig === mergeSig) return;
  bar.dataset.sig = mergeSig;
  const custom = h("input", {
    type: "number", class: "share__custom", inputmode: "numeric", min: 2, max: 20,
    hidden: !isCustom, value: String(state.mergeShare), "aria-label": t("share_custom_aria"),
    oninput: (e) => { const n = parseInt(e.target.value, 10); if (n >= 2 && n <= 20) state.mergeShare = n; },
  });
  const seg = h("div", { class: "seg share__seg", role: "group", "aria-label": t("share_label") },
    ...presets.map((n) => h("button", { type: "button", "aria-pressed": String(!isCustom && state.mergeShare === n),
      onclick: () => { state.mergeShare = n; state.mergeCustom = false; renderMergeBar(); } }, n === 1 ? t("share_solo") : t("share_n", n))),
    h("button", { type: "button", "aria-pressed": String(isCustom), onclick: () => {
      state.mergeCustom = true; if (state.mergeShare < 2) state.mergeShare = 5;
      renderMergeBar();
      queueMicrotask(() => { const el = bar.querySelector(".share__custom"); el?.focus(); el?.select(); });
    } }, t("share_custom")));
  const ta = h("textarea", { rows: 2, maxlength: 600, placeholder: t("share_note_ph"), oninput: (e) => { state.mergeNote = e.target.value; } });
  ta.value = state.mergeNote;
  const go = h("button", {
    class: "btn btn--sm", type: "button", disabled: picked.length < 2 || overPhotos,
    onclick: () => submitMerge(go),
  }, t("merge_go"));
  const cancel = h("button", { class: "btn btn--outline btn--sm", type: "button", onclick: () => {
    state.merging = false; state.mergeIds.clear(); renderMergeBar(); renderMeals();
  } }, t("cancel"));
  bar.replaceChildren(...[
    h("div", { class: "mergebar__top" },
      h("h3", { class: "card__title" }, t("merge_title")),
      h("span", { class: "mergebar__count num" }, t("merge_count", picked.length, photoCount))),
    h("div", { class: "field" }, h("span", { class: "field__label" }, t("share_label")), h("div", { class: "share__row" }, seg, custom)),
    h("label", { class: "field" }, h("span", { class: "field__label" }, t("merge_note_label")), ta),
    overPhotos ? h("p", { class: "formerr", role: "alert" }, t("merge_too_many", MAX_MEAL_PHOTOS)) : null,
    h("div", { class: "meal__actions" }, go, cancel),
  ].filter(Boolean));
}

async function submitMerge(btn) {
  const ids = [...state.mergeIds];
  if (ids.length < 2) return;
  btn.classList.add("is-loading"); btn.disabled = true;
  try {
    const meal = await api("/api/meals/merge", { json: { meal_ids: ids, shared_by: state.mergeShare, note: state.mergeNote.trim() } });
    state.merging = false; state.mergeIds.clear(); state.mergeNote = ""; state.mergeCustom = false; state.mergeShare = 2;
    state.seen.set(meal.id, "analyzing"); state.open.add(meal.id);
    toast(t("merge_done"));
    await loadDay({ quiet: true });
  } catch (e) {
    toast(errText(e.message));
    btn.classList.remove("is-loading"); btn.disabled = false;
  }
}

function renderMeals() {
  const box = $("meals");
  renderMergeBar();
  const meals = state.data.meals.filter((m) => !state.hidden.has(m.id));
  if (!meals.length) {
    box.replaceChildren(h("div", { class: "meals__empty" }, h("b", null, t("empty_title")), h("p", null, t("empty_body")),
      h("button", { class: "btn btn--sm", type: "button", onclick: () => openComposer("photo") }, t("empty_cta"))));
    return;
  }
  // Keyed sync: a card is rebuilt only when its data or UI state changed, so
  // polling never wipes a correction the user is typing into another card.
  const old = new Map([...box.children].filter((c) => c.dataset.id).map((c) => [c.dataset.id, c]));
  const next = meals.map((m) => {
    const sig = JSON.stringify([m, state.open.has(m.id), state.fixing.has(m.id), state.editing.has(m.id), state.merging, state.mergeIds.has(m.id), state.lang]);
    const prev = old.get(String(m.id));
    if (prev && prev.dataset.sig === sig) return prev;
    const card = mealCard(m);
    card.dataset.id = m.id; card.dataset.sig = sig;
    if (prev) card.style.animation = "none";
    return card;
  });
  box.replaceChildren(...next);
  for (const m of meals) {
    const was = state.seen.get(m.id);
    if (was === "analyzing" && m.status === "done" && m.result.is_food) celebrate(box.querySelector(`[data-kcal="${m.id}"]`));
    state.seen.set(m.id, m.status);
  }
}

function renderCoach() {
  const box = $("coach"), review = state.data.review, done = state.data.totals.meals > 0;
  const busy = review && review.status === "analyzing", r = review && review.result;
  const btn = h("button", { class: `btn ${r ? "btn--soft" : ""} btn--sm${busy ? " is-loading" : ""}`, type: "button", disabled: busy || !done, onclick: startReview },
    busy ? t("coach_busy") : r ? t("coach_again") : t("coach_cta"));
  const kids = [h("h2", { class: "card__title" }, t("coach_title"))];
  if (r) {
    kids.push(h("p", { class: "coach__headline" }, h("span", { class: "hl" }, L(r, "headline"))), h("p", null, L(r, "summary")),
      h("div", { class: "coach__cols" },
        h("div", null, h("h3", null, t("wins")), h("ul", null, (r[`wins_${state.lang}`] || []).map((x) => h("li", null, x)))),
        h("div", null, h("h3", null, t("fixes")), h("ul", { class: "fixes" }, (r[`fixes_${state.lang}`] || []).map((x) => h("li", null, x))))),
      h("div", { class: "coach__next" }, h("h3", null, t("next_meal")), h("p", null, L(r, "next_meal"))));
  } else {
    kids.push(h("p", { class: "lede" }, done ? t("coach_lede") : t("coach_need")));
  }
  if (review && review.status === "error") kids.push(h("p", { class: "formerr" }, errText(review.error)));
  kids.push(h("div", null, btn));
  box.replaceChildren(...kids);
}

function renderNext() {
  const box = $("next"), d = state.data;
  box.hidden = state.day !== today(); // "next" only means something for today
  if (box.hidden) return;
  const s = d.suggestion, busy = !!s && s.status === "analyzing", r = s && s.result, tg = d.targets;
  const kids = [h("h2", { class: "card__title" }, t("next_title"))];
  const left = (k) => fmt(Math.max(tg[k] - d.totals[k], 0));
  kids.push(h("p", { class: "lede" }, tg ? t("next_left", left("kcal"), left("carbs_g"), left("protein_g"), left("fat_g")) : t("next_lede")));
  if (r) {
    kids.push(h("p", { class: "next__intro" }, L(r, "intro")),
      h("ol", { class: "next__list" }, r.options.map((o) => h("li", null,
        h("div", { class: "next__head" }, h("h3", null, L(o, "name")), h("span", { class: "num" }, `${fmt(o.kcal)} ${t("kcal")}`)),
        L(o, "portion") ? h("small", null, L(o, "portion")) : null, macroLine(o), h("p", null, L(o, "why"))))));
    if (r.meals_at !== d.totals.meals) kids.push(h("p", { class: "guess" }, t("next_stale")));
  }
  if (s && s.status === "error") kids.push(h("p", { class: "formerr" }, errText(s.error)));
  const ta = h("textarea", { rows: 2, maxlength: 300, placeholder: t("next_ph"), oninput: (e) => { state.suggest.note = e.target.value; } });
  ta.value = state.suggest.note;
  const menu = state.suggest.file
    ? h("span", { class: "next__menu" }, t("next_menu_on"), h("button", { class: "linkbtn", type: "button", onclick: () => { state.suggest.file = null; renderNext(); } }, t("next_menu_x")))
    : h("label", { class: "linkbtn next__pick" }, h("input", { type: "file", accept: "image/*", class: "sr-only", onchange: (e) => { state.suggest.file = e.target.files[0] || null; renderNext(); } }), t("next_menu"));
  const btn = h("button", { class: `btn ${r ? "btn--soft " : ""}btn--sm${busy ? " is-loading" : ""}`, type: "button", disabled: busy,
    onclick: () => { btn.classList.add("is-loading"); btn.disabled = true; startSuggest(); } }, busy ? t("next_busy") : r ? t("next_again") : t("next_cta"));
  kids.push(h("label", { class: "field" }, h("span", { class: "field__label" }, t("next_note_label")), ta), h("div", { class: "next__row" }, btn, menu));
  box.replaceChildren(...kids);
}

async function startSuggest() {
  const fd = new FormData();
  fd.set("now", `${today()}T${nowTime()}`); fd.set("request", state.suggest.note.trim());
  try {
    if (state.suggest.file) fd.set("photo", await shrink(state.suggest.file, { max: 1568, quality: 0.85 }), "menu.jpg");
    await api(`/api/day/${state.day}/suggest`, { method: "POST", body: fd });
    state.suggest.file = null;
  } catch (e) { toast(errText(e.message)); renderNext(); }
  loadDay({ quiet: true });
}

function renderToday() {
  if (!state.data) return;
  dayTitle(); renderEnergy(); renderMeals(); renderNext(); renderCoach();
}

async function loadDay({ quiet } = {}) {
  clearTimeout(state.pollTimer);
  const day = state.day;
  let data;
  try { data = await api(`/api/day/${day}`); }
  catch (e) { if (!quiet) toast(e.message); state.pollTimer = setTimeout(() => loadDay({ quiet: true }), 5000); return; }
  if (day !== state.day) return;
  const prev = state.data, sameDay = prev && prev.day === day;
  state.data = data; state.targets = data.targets;
  if (!sameDay) { state.shownKcal = 0; state.seen.clear(); }
  if (!sameDay || JSON.stringify([prev.totals, prev.targets]) !== JSON.stringify([data.totals, data.targets])) renderEnergy();
  if (!sameDay || JSON.stringify(prev.review) !== JSON.stringify(data.review) || prev.totals.meals !== data.totals.meals) renderCoach();
  const nextKey = (x) => JSON.stringify([x.suggestion, x.totals, x.targets]);
  if (!sameDay || nextKey(prev) !== nextKey(data)) renderNext();
  if (!sameDay) dayTitle();
  renderMeals();
  const waiting = data.meals.some((m) => m.status === "analyzing" || (m.result && m.result.pending)) || [data.review, data.suggestion].some((x) => x && x.status === "analyzing");
  if (waiting) state.pollTimer = setTimeout(() => loadDay({ quiet: true }), 1000);
}

function goDay(day, time) {
  if (day > today()) return;
  state.day = day; state.open.clear(); state.fixing.clear(); state.editing.clear();
  state.merging = false; state.mergeIds.clear();
  $("time").value = time || (day === today() ? nowTime() : "12:00");
  $("date").value = day; $("date").max = today();
  if (!state.typeTouched) setType(guessType($("time").value));
  renderQuickLog();
  loadDay();
}

async function reanalyze(id, correction) {
  try { await api(`/api/meals/${id}/reanalyze`, { json: { correction } }); state.fixing.delete(id); }
  catch (e) { toast(errText(e.message)); }
  loadDay({ quiet: true });
}

function removeMeal(m) {
  // Optimistic: hide now, delete on the server once the Undo window closes.
  state.hidden.add(m.id); renderMeals();
  let undone = false;
  toast(t("deleted"), { label: t("undo"), run: () => { undone = true; state.hidden.delete(m.id); renderMeals(); } });
  setTimeout(async () => {
    if (undone) return;
    try { await api(`/api/meals/${m.id}`, { method: "DELETE" }); } catch (e) { toast(e.message); }
    state.hidden.delete(m.id); state.open.delete(m.id);
    loadDay({ quiet: true });
  }, 5400);
}

// Log an earlier meal again from its stored numbers; the server makes no AI call.
async function repeatMeal(id, day, time, type, message) {
  const meal = await api(`/api/meals/${id}/repeat`, { json: { eaten_at: `${day}T${time}`, meal_type: type } });
  state.seen.set(meal.id, "done");
  celebrate();
  toast(message, { label: t("undo"), run: async () => {
    try { await api(`/api/meals/${meal.id}`, { method: "DELETE" }); } catch (e) { toast(e.message); }
    loadDay({ quiet: true });
  } });
  if (day !== state.day) goDay(day); else await loadDay({ quiet: true });
}

async function logAgain(m, btn) {
  btn.classList.add("is-loading"); btn.disabled = true;
  const time = nowTime();
  try { await repeatMeal(m.id, today(), time, guessType(time), t("again_done")); }
  catch (e) { toast(errText(e.message)); }
  finally { btn.classList.remove("is-loading"); btn.disabled = false; }
}

async function toggleFav(m, { fromStrip = false } = {}) {
  const next = !m.favorite;
  try {
    await api(`/api/meals/${m.id}`, { method: "PATCH", json: { favorite: next } });
    if (fromStrip && !next) {
      toast(t("fav_removed"), { label: t("undo"), run: async () => {
        try { await api(`/api/meals/${m.id}`, { method: "PATCH", json: { favorite: true } }); } catch (e) { toast(e.message); }
        loadFavs(); loadDay({ quiet: true });
      } });
    }
  } catch (e) { toast(e.message); }
  loadDay({ quiet: true }); loadFavs();
}

async function loadFavs() {
  try { state.favs = (await api("/api/favorites")).meals; } catch { return; }
  renderFavs();
}

function renderFavs() {
  const box = $("favs"), btn = $("quick-favs");
  const has = state.favs.length > 0;
  if (btn) {
    btn.hidden = !has;
    btn.setAttribute("aria-expanded", String(state.favsOpen && has));
  }
  box.hidden = !has || !state.favsOpen || state.composerOpen;
  if (box.hidden) { delete box.dataset.sig; return; }
  const tagged = state.favs.map((m) => ({ m, cat: favCategory(m) }));
  const counts = new Map(FAV_CATS.map((c) => [c, 0]));
  for (const x of tagged) counts.set(x.cat, (counts.get(x.cat) || 0) + 1);
  const present = FAV_CATS.filter((c) => counts.get(c) > 0);
  if (state.favCat !== "all" && !counts.get(state.favCat)) state.favCat = "all";
  const favSig = JSON.stringify([state.favs.map((m) => [m.id, m.kcal, m.protein_g, m.thumb_url, m.meal_type, m.note, m.result?.title_zh, m.result?.title_en]), state.favCat, state.lang]);
  if (box.dataset.sig === favSig) return;
  box.dataset.sig = favSig;
  const ordered = tagged
    .filter((x) => state.favCat === "all" || x.cat === state.favCat)
    .sort((a, b) => FAV_CATS.indexOf(a.cat) - FAV_CATS.indexOf(b.cat));
  const tabs = present.length > 1
    ? h("div", { class: "favs__tabs", role: "group", "aria-label": t("fav_cat_group") },
      ["all", ...present].map((c) => h("button", { class: "favs__tab", type: "button", "aria-pressed": String(state.favCat === c),
        onclick: () => { state.favCat = c; renderFavs(); } },
        t(`fav_${c}`), h("span", null, String(c === "all" ? tagged.length : counts.get(c))))))
    : null;
  box.replaceChildren(...[
    h("h2", { class: "section-h" }, t("favs_title")),
    h("p", { class: "lede" }, t("favs_lede")),
    tabs,
    h("div", { class: "favs__row" }, ordered.map(({ m, cat }) => {
      const title = L(m.result, "title");
      const parts = [];
      if (state.favCat === "all") parts.push(t(`fav_${cat}`));
      parts.push(`${fmt(m.kcal)} ${t("kcal")}`);
      if (m.protein_g >= 5) parts.push(`${t("protein_s")} ${fmt(m.protein_g)}g`);
      return h("div", { class: "fav" },
        h("button", { class: "fav__go", type: "button", onclick: (e) => logFav(m, e.currentTarget) },
          thumb(m),
          h("span", { class: "fav__info" }, h("b", null, title), h("small", { class: "num" }, parts.join(" · ")))),
        h("button", { class: "fav__x", type: "button", "aria-label": t("fav_remove", title), title: t("fav_remove", title),
          onclick: () => toggleFav(m, { fromStrip: true }) }, h("span", { html: ICON.x })));
    })),
  ].filter(Boolean));
}

async function logFav(m, btn) {
  const time = state.day === today() ? nowTime() : ($("time").value || "12:00");
  btn.disabled = true;
  try {
    await repeatMeal(m.id, state.day, time, state.typeTouched ? state.mealType : guessType(time), t("fav_logged", L(m.result, "title")));
    state.typeTouched = false;
    state.favsOpen = false;
    renderFavs();
  } catch (e) { toast(errText(e.message)); }
  finally { btn.disabled = false; }
}

async function startReview() {
  try { await api(`/api/day/${state.day}/review`, { json: { now: `${today()}T${nowTime()}` } }); }
  catch (e) { toast(errText(e.message)); }
  loadDay({ quiet: true });
}

// --------------------------------------------------------------- composer
function renderQuickLog() {
  const bar = $("quick-drop"), form = $("composer");
  if (!bar || !form) return;
  const past = state.day !== today(), label = shortDayLabel(state.day);
  const title = past ? t("quick_title_past", label) : t("quick_title_today");
  $("quicklog-title").textContent = title;
  $("composer-title").textContent = title;
  const ctx = $("quicklog-ctx");
  ctx.hidden = !past;
  if (past) ctx.textContent = t("quick_ctx_past", label);
  $("composer-close").setAttribute("aria-label", t("close"));
  $("composer-close").title = t("close");
  bar.hidden = state.composerOpen;
  form.hidden = !state.composerOpen;
  renderFavs();
}

function openComposer(mode) {
  if (mode) {
    state.logMode = mode;
    store.set("dietcoach.mode", mode);
  }
  state.composerOpen = true;
  state.favsOpen = false;
  $("date").value = state.day; $("date").max = today();
  if (!$("time").value) $("time").value = state.day === today() ? nowTime() : "12:00";
  if (!state.typeTouched) setType(guessType($("time").value));
  composerError("");
  renderQuickLog(); renderMode(); renderPhotos();
  if (state.logMode === "text") queueMicrotask(() => $("note").focus());
}

function closeComposer() {
  state.composerOpen = false;
  composerError("");
  renderQuickLog();
}

function guessType(time = nowTime()) {
  const [hh, mm] = time.split(":").map(Number), hr = hh + (mm || 0) / 60;
  return hr < 10.5 ? "breakfast" : hr < 14.5 ? "lunch" : hr < 17 ? "snack" : hr < 21.5 ? "dinner" : "snack";
}

function setType(type) {
  state.mealType = type;
  $("types").replaceChildren(...TYPES.map((x) => h("button", { class: "chip", type: "button", "aria-pressed": String(x === type),
    onclick: () => { state.typeTouched = true; setType(x); } }, t(x))));
}

// Phone photos are 3 to 12 MB; shrink in the browser so the upload is quick on
// cellular. Uses off-main-thread createImageBitmap when available and falls back
// to Image / original file if the browser can't decode it.
function shrinkOpts(kind) {
  return kind === "label" ? { max: 1568, quality: 0.85 } : { max: 1280, quality: 0.80 };
}

function canvasToBlob(canvas, quality, fallback) {
  return new Promise((resolve) => canvas.toBlob((blob) => resolve(blob || fallback), "image/jpeg", quality));
}

async function shrink(file, { max = 1280, quality = 0.80 } = {}) {
  const encode = (src, w, h) => {
    if (file.type === "image/jpeg" && file.size <= 220 * 1024 && Math.max(w, h) <= max) return Promise.resolve(file);
    const k = Math.min(1, max / Math.max(w, h));
    const c = document.createElement("canvas");
    c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k));
    c.getContext("2d").drawImage(src, 0, 0, c.width, c.height);
    return canvasToBlob(c, quality, file);
  };
  if (typeof createImageBitmap === "function") {
    try {
      const bmp = await createImageBitmap(file);
      try { return await encode(bmp, bmp.width, bmp.height); }
      finally { bmp.close(); }
    } catch { /* fall through to Image */ }
  }
  return new Promise((resolve) => {
    const url = URL.createObjectURL(file), img = new Image();
    img.onload = () => {
      const p = encode(img, img.naturalWidth, img.naturalHeight);
      URL.revokeObjectURL(url);
      p.then(resolve);
    };
    img.onerror = () => { URL.revokeObjectURL(url); resolve(file); };
    img.src = url;
  });
}

// Pre-shrink selected photos in the background so tapping Analyze uploads at once.
function getShrunk(item, kind) {
  const opts = shrinkOpts(kind);
  const key = `${opts.max}:${opts.quality}`;
  if (!item._shrunk || item._shrunk.key !== key) {
    item._shrunk = { key, promise: shrink(item.file, opts) };
  }
  return item._shrunk.promise;
}

const BATCH_CONCURRENCY = 3;
async function runPool(items, limit, worker) {
  let next = 0;
  const run = async () => {
    while (next < items.length) {
      const i = next++;
      await worker(items[i], i);
    }
  };
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, run));
}

// When the photo was taken, from its EXIF (DateTimeOriginal, else DateTime).
// Returns { day: "YYYY-MM-DD", time: "HH:MM" } or null if the file carries none.
async function photoTaken(file) {
  try {
    const v = new DataView(await file.slice(0, 262144).arrayBuffer());
    if (v.getUint16(0) !== 0xffd8) return null;
    let base = 0;
    for (let o = 2; o + 10 < v.byteLength;) {
      const marker = v.getUint16(o), len = v.getUint16(o + 2);
      if (marker === 0xffe1 && v.getUint32(o + 4) === 0x45786966) { base = o + 10; break; }
      if ((marker & 0xff00) !== 0xff00 || marker === 0xffda) return null;
      o += 2 + len;
    }
    if (!base) return null;
    const le = v.getUint16(base) === 0x4949;
    const entries = (ifd) => {
      const out = new Map(), n = v.getUint16(base + ifd, le);
      for (let i = 0; i < n; i++) { const e = base + ifd + 2 + i * 12; out.set(v.getUint16(e, le), v.getUint32(e + 8, le)); }
      return out;
    };
    const text = (off) => { let x = ""; for (let i = 0; i < 19; i++) x += String.fromCharCode(v.getUint8(base + off + i)); return x; };
    const ifd0 = entries(v.getUint32(base + 4, le));
    const exif = ifd0.has(0x8769) ? entries(ifd0.get(0x8769)) : new Map();
    const off = exif.get(0x9003) ?? exif.get(0x9004) ?? ifd0.get(0x0132);
    const m = off && /^(\d{4}):(\d{2}):(\d{2}) (\d{2}):(\d{2}):\d{2}$/.exec(text(off));
    if (!m || +m[1] < 2000 || +m[4] > 23 || +m[5] > 59) return null;
    const day = `${m[1]}-${m[2]}-${m[3]}`;
    return dayStr(parseDay(day)) === day ? { day, time: `${m[4]}:${m[5]}` } : null;
  } catch { return null; } // truncated or odd file: just keep the current time
}

const MAX_BATCH = 20;
const MAX_MEAL_PHOTOS = 10;

// One photo (or merged multi-photo meal): first capture time becomes the form's default.
function usePhotoTime(p) {
  const when = p.when;
  if (!when || state.photos[0] !== p) return;
  if (when.day !== state.day) {
    goDay(when.day, when.time);
    toast(t("photo_date", parseDay(when.day).toLocaleDateString(locale(), { month: "short", day: "numeric" }), when.time));
  } else {
    $("time").value = when.time;
    if (!state.typeTouched) setType(guessType(when.time));
  }
}

function renderMode() {
  $("mode").replaceChildren(...["photo", "label", "text"].map((m) => h("button", { type: "button", "aria-pressed": String(state.logMode === m),
    onclick: () => { state.logMode = m; store.set("dietcoach.mode", m); composerError(""); renderMode(); renderPhotos(); if (m === "text") $("note").focus(); } }, t(`mode_${m}`))));
}

function renderShare() {
  const field = $("share-field"), seg = $("share"), custom = $("share-custom");
  field.hidden = state.logMode === "label";
  if (field.hidden) return;
  const presets = [1, 2, 3, 4];
  const isCustom = state.shareCustom || !presets.includes(state.sharedBy);
  seg.replaceChildren(
    ...presets.map((n) => h("button", { type: "button", "aria-pressed": String(!isCustom && state.sharedBy === n),
      onclick: () => { state.sharedBy = n; state.shareCustom = false; renderPhotos(); } }, n === 1 ? t("share_solo") : t("share_n", n))),
    h("button", { type: "button", "aria-pressed": String(isCustom), onclick: () => {
      state.shareCustom = true;
      if (state.sharedBy < 2) state.sharedBy = 5;
      custom.value = String(state.sharedBy);
      renderPhotos();
      queueMicrotask(() => { custom.focus(); custom.select(); });
    } }, t("share_custom")));
  custom.hidden = !isCustom;
  custom.setAttribute("aria-label", t("share_custom_aria"));
  if (isCustom && document.activeElement !== custom) custom.value = String(state.sharedBy);
}

function renderPhotos() {
  const text = state.logMode === "text", label = state.logMode === "label", list = state.photos, n = text ? 0 : list.length;
  const multi = n > 1;
  const shared = !label && state.sharedBy > 1 ? state.sharedBy : 1;
  const box = $("previews");
  $("drop").hidden = text;
  $("drop-label").textContent = t(label ? "label_photo" : "add_photo");
  $("drop-hint").textContent = t("drop_hint");
  $("note-label").textContent = t(text ? "describe_label" : label ? "label_note" : "note_label");
  $("note").placeholder = t(text ? "describe_ph" : label ? "label_ph" : shared > 1 ? "share_note_ph" : "note_ph");
  $("note").rows = text ? 4 : 2;
  box.replaceChildren(...list.map((p) => h("figure", { class: "shot" },
    h("img", { src: p.url, alt: "" }),
    h("button", { class: "shot__x", type: "button", "aria-label": t("remove_photo"),
      onclick: (e) => { e.preventDefault(); removePhoto(p); } }, h("span", { html: ICON.x })))),
    ...(multi && n < MAX_MEAL_PHOTOS ? [h("span", { class: "shot shot--add" }, h("b", { "aria-hidden": "true" }, "+"), t("add_more"))] : []));
  box.hidden = !n; box.classList.toggle("is-one", n === 1);
  $("drop").classList.toggle("has-photo", n > 0);
  $("photo-clear").hidden = !n; $("photo-clear").textContent = t(multi ? "remove_photos" : "remove_photo");
  renderShare();
  const notice = $("merge-notice");
  notice.hidden = !multi;
  if (multi) $("merge-hint-text").textContent = t("merge_hint", n);
  let cta = t(label ? "analyze_label" : "analyze");
  if (multi && shared > 1) cta = t("analyze_shared_photos", shared, n);
  else if (multi) cta = t("analyze_photos", n);
  else if (shared > 1) cta = t("analyze_shared", shared);
  $("submit").querySelector("span").textContent = cta;
}

async function addPhotos(files) {
  const picked = [...files].filter((f) => !f.type || f.type.startsWith("image/"));
  if (!picked.length) return;
  if (state.photos.length + picked.length > MAX_MEAL_PHOTOS) {
    state.batchMode = state.logMode === "label" ? "label" : "photo";
    const carry = state.photos.map((p) => p.file);
    clearPhotos();
    closeComposer();
    location.hash = "#log";
    await addBatchPhotos([...carry, ...picked]);
    return;
  }
  if (state.logMode === "text") {
    state.logMode = "photo";
    store.set("dietcoach.mode", "photo");
  }
  const items = picked.map((file) => ({ file, url: URL.createObjectURL(file), when: null }));
  state.photos.push(...items);
  $("photo").value = ""; $("quick-photo").value = "";
  openComposer();
  const kind = state.logMode === "label" ? "label" : "meal";
  runPool(items, 2, (p) => getShrunk(p, kind));
  await Promise.all(items.map(async (p) => { const w = await photoTaken(p.file); p.when = w && w.day <= today() ? w : null; }));
  renderPhotos();
  if (items.length) usePhotoTime(items[0]);
}

function removePhoto(p) {
  URL.revokeObjectURL(p.url);
  state.photos = state.photos.filter((x) => x !== p);
  renderPhotos();
}

function clearPhotos(keep = []) {
  for (const p of state.photos) if (!keep.includes(p)) URL.revokeObjectURL(p.url);
  state.photos = keep; $("photo").value = ""; $("quick-photo").value = ""; renderPhotos();
}

function moveToBatch() {
  if (!state.photos.length) return;
  const moved = state.photos;
  state.photos = [];
  $("photo").value = ""; $("quick-photo").value = "";
  state.batchMode = state.logMode === "label" ? "label" : "photo";
  const room = MAX_BATCH - state.batchPhotos.length;
  if (moved.length > room) toast(t("batch_cap", MAX_BATCH));
  for (const p of moved.slice(room)) URL.revokeObjectURL(p.url);
  state.batchPhotos.push(...moved.slice(0, room));
  closeComposer();
  location.hash = "#log";
  renderBatchMode(); renderBatch();
}

function composerError(msg) { const el = $("composer-err"); el.textContent = msg; el.hidden = !msg; }

async function postMeal({ day, time, type, note, items = [], files = [], sharedBy = 1, kind }) {
  const resolvedKind = kind || (state.logMode === "label" ? "label" : "meal");
  const fd = new FormData();
  fd.set("eaten_at", `${day}T${time}`); fd.set("meal_type", type); fd.set("note", note);
  fd.set("kind", resolvedKind);
  if (sharedBy > 1) fd.set("shared_by", String(sharedBy));
  const blobs = items.length
    ? await Promise.all(items.map((it) => getShrunk(it, resolvedKind)))
    : await Promise.all(files.filter(Boolean).map((f) => shrink(f, shrinkOpts(resolvedKind))));
  if (blobs.length === 1) {
    fd.set("photo", blobs[0], "meal.jpg");
  } else {
    for (const [i, blob] of blobs.entries()) fd.append("photos", blob, `meal_${i + 1}.jpg`);
  }
  const meal = await api("/api/meals", { method: "POST", body: fd });
  state.seen.set(meal.id, "analyzing");
  return meal;
}

async function submitMeal(e) {
  e.preventDefault();
  const btn = $("submit"), note = $("note").value.trim(), text = state.logMode === "text", label = state.logMode === "label";
  const photos = text ? [] : state.photos;
  if (!photos.length && (label || !note)) {
    composerError(t(text ? "need_text" : label ? "need_label" : "need_input"));
    btn.classList.remove("is-error"); void btn.offsetWidth; btn.classList.add("is-error");
    return;
  }
  btn.classList.add("is-loading"); btn.disabled = true;
  try {
    const meal = await postMeal({
      day: state.day, time: $("time").value || nowTime(), type: state.mealType, note,
      items: photos, sharedBy: label ? 1 : state.sharedBy,
      kind: label ? "label" : "meal",
    });
    state.open.add(meal.id);
    clearPhotos(); $("note").value = ""; state.typeTouched = false;
    state.sharedBy = 1; state.shareCustom = false;
    closeComposer();
    await loadDay({ quiet: true });
  } catch (err) {
    composerError(err.message === "unreadable image" ? t("failed") : err.message);
  } finally {
    btn.classList.remove("is-loading"); btn.disabled = false; renderPhotos();
  }
}

// ------------------------------------------------------------------ batch
function batchError(msg) { const el = $("batch-err"); el.textContent = msg; el.hidden = !msg; }

function renderBatchMode() {
  const box = $("batch-mode");
  if (!box) return;
  box.replaceChildren(...["photo", "label"].map((m) => h("button", { type: "button", "aria-pressed": String(state.batchMode === m),
    onclick: () => { state.batchMode = m; batchError(""); renderBatchMode(); renderBatch(); } }, t(`batch_mode_${m}`))));
}

function renderBatch() {
  const list = state.batchPhotos, n = list.length, label = state.batchMode === "label";
  const box = $("batch-previews");
  $("batch-drop-label").textContent = t(label ? "batch_add_label" : "batch_add");
  $("batch-drop-hint").textContent = t("drop_hint");
  const fallbackDay = $("batch-date")?.value || state.day;
  const stamp = (p) => !p.when ? t("no_time") : `${+p.when.day.slice(5, 7)}/${+p.when.day.slice(8)} ${p.when.time}`;
  box.replaceChildren(...list.map((p) => h("figure", { class: "shot" },
    h("img", { src: p.url, alt: "" }),
    h("figcaption", { class: `num${p.when ? "" : " is-missing"}` }, stamp(p)),
    h("button", { class: "shot__x", type: "button", "aria-label": t("remove_photo"),
      onclick: (e) => { e.preventDefault(); removeBatchPhoto(p); } }, h("span", { html: ICON.x })))),
    ...(n > 0 && n < MAX_BATCH ? [h("span", { class: "shot shot--add" }, h("b", { "aria-hidden": "true" }, "+"), t("add_more"))] : []));
  box.hidden = !n;
  $("batch-drop").classList.toggle("has-photo", n > 0);
  $("batch-clear").hidden = !n; $("batch-clear").textContent = t(n > 1 ? "remove_photos" : "remove_photo");
  const summary = $("batch-summary");
  summary.hidden = !n;
  if (n) {
    const days = new Set(list.map((p) => (p.when ? p.when.day : fallbackDay)));
    const missing = list.filter((p) => !p.when).length;
    summary.textContent = t("batch_summary", n, days.size, missing);
  }
  $("batch-submit-label").textContent = n ? t("analyze_n", n) : t("batch_analyze_empty");
}

async function addBatchPhotos(files) {
  const picked = [...files].filter((f) => !f.type || f.type.startsWith("image/"));
  if (!picked.length) return;
  const room = MAX_BATCH - state.batchPhotos.length;
  if (picked.length > room) toast(t("batch_cap", MAX_BATCH));
  const items = picked.slice(0, room).map((file) => ({ file, url: URL.createObjectURL(file), when: null }));
  state.batchPhotos.push(...items);
  $("batch-photo").value = ""; batchError(""); renderBatch();
  const kind = state.batchMode === "label" ? "label" : "meal";
  runPool(items, 2, (p) => getShrunk(p, kind));
  await Promise.all(items.map(async (p) => { const w = await photoTaken(p.file); p.when = w && w.day <= today() ? w : null; }));
  renderBatch();
}

function removeBatchPhoto(p) {
  URL.revokeObjectURL(p.url);
  state.batchPhotos = state.batchPhotos.filter((x) => x !== p);
  renderBatch();
}

function clearBatchPhotos(keep = []) {
  for (const p of state.batchPhotos) if (!keep.includes(p)) URL.revokeObjectURL(p.url);
  state.batchPhotos = keep; $("batch-photo").value = ""; renderBatch();
}

async function submitBatchForm(e) {
  e.preventDefault();
  const btn = $("batch-submit"), label = $("batch-submit-label");
  if (!state.batchPhotos.length) {
    batchError(t("batch_need"));
    btn.classList.remove("is-error"); void btn.offsetWidth; btn.classList.add("is-error");
    return;
  }
  const fallbackDay = $("batch-date").value || today();
  const fallbackTime = $("batch-time").value || nowTime();
  const kind = state.batchMode === "label" ? "label" : "meal";
  const queue = [...state.batchPhotos].sort((a, b) =>
    `${a.when ? a.when.day : fallbackDay}${a.when ? a.when.time : fallbackTime}`.localeCompare(`${b.when ? b.when.day : fallbackDay}${b.when ? b.when.time : fallbackTime}`));
  btn.classList.add("is-loading"); btn.disabled = true; batchError("");
  const days = new Set(), failed = [];
  let started = 0;
  try {
    await runPool(queue, BATCH_CONCURRENCY, async (p) => {
      label.textContent = t("uploading", ++started, queue.length);
      const day = p.when ? p.when.day : fallbackDay, time = p.when ? p.when.time : fallbackTime;
      try { await postMeal({ day, time, type: guessType(time), note: "", items: [p], kind }); days.add(day); }
      catch { failed.push(p); }
    });
    const ok = queue.length - failed.length;
    clearBatchPhotos(failed);
    if (failed.length) batchError(t("batch_failed", failed.length));
    if (!ok) return;
    toast(t("batch_done", ok, days.size));
    const latestDay = [...days].sort().pop();
    if (days.has(state.day)) await loadDay({ quiet: true });
    else if (latestDay) goDay(latestDay);
    if (!failed.length) location.hash = "#today";
  } finally {
    btn.classList.remove("is-loading"); btn.disabled = false; renderBatch();
  }
}

// ----------------------------------------------------------------- trends
function niceMax(v) {
  if (v <= 0) return 10;
  const mag = Math.pow(10, Math.floor(Math.log10(v)));
  for (const k of [1, 1.5, 2, 3, 4, 5, 6, 8, 10]) if (k * mag >= v) return k * mag;
  return 10 * mag;
}

const activeChartHiders = new Set();

function barChart({ days, key, cls, title, unit, target, height = 150, wide }) {
  const NS = "http://www.w3.org/2000/svg";
  const s = (tag, attrs) => { const el = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v); return el; };
  const wrap = h("figure", { class: `card chart ${cls}${wide ? " chart--wide" : ""}` },
    h("figcaption", { class: "chart__head" },
      h("h2", { class: "chart__title" }, h("i", { class: "dot", "aria-hidden": "true" }), title),
      target ? h("span", { class: "chart__key num" }, h("i", { "aria-hidden": "true" }), `${t("target")} ${fmt(target)} ${unit}`) : null));
  const draw = () => {
    wrap.querySelector("svg")?.remove(); wrap.querySelector(".tip")?.remove();
    const W = Math.max(wrap.clientWidth - parseFloat(getComputedStyle(wrap).paddingLeft) * 2, 200), H = height;
    const m = { l: 38, r: 6, t: 8, b: 20 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
    const max = niceMax(Math.max(target || 0, ...days.map((d) => d[key])));
    const y = (v) => m.t + ph - (v / max) * ph, slot = pw / days.length, bw = Math.max(Math.min(slot - 2, 26), 2);
    const svg = s("svg", { viewBox: `0 0 ${W} ${H}`, height: H, role: "group", "aria-label": title });
    for (const v of [0, max / 2, max]) {
      svg.append(s("line", { class: "grid", x1: m.l, x2: W - m.r, y1: y(v), y2: y(v) }));
      const lab = s("text", { class: "axis", x: m.l - 6, y: y(v) + 3, "text-anchor": "end" }); lab.textContent = fmt(v); svg.append(lab);
    }
    const maxTicks = Math.max(3, Math.floor(pw / 46));
    const every = Math.ceil(days.length / maxTicks), bars = [];
    const tip = h("div", { class: "tip", hidden: true });
    const showIdx = (i) => {
      const d = days[i], dd = parseDay(d.day);
      bars.forEach((b, j) => b && b.classList.toggle("is-hot", j === i));
      wrap.classList.add("is-hot");
      tip.replaceChildren(h("b", { class: "num" }, d.meals ? `${fmt(d[key])} ${unit}` : t("not_logged")),
        dd.toLocaleDateString(locale(), { weekday: "short", month: "short", day: "numeric" }),
        d.meals ? ` · ${t("n_meals", d.meals)}` : "", d.meals && target ? ` · ${t("pct_target", Math.round((d[key] / target) * 100))}` : "");
      tip.hidden = false;
      const half = tip.offsetWidth / 2, left = svg.offsetLeft + m.l + slot * i + slot / 2;
      tip.style.left = `${Math.min(Math.max(left, half + 4), wrap.clientWidth - half - 4)}px`;
      tip.style.top = `${svg.offsetTop - 4}px`;
    };
    const hide = () => { tip.hidden = true; wrap.classList.remove("is-hot"); bars.forEach((b) => b && b.classList.remove("is-hot")); };
    activeChartHiders.add(hide);
    const openDay = (d) => { goDay(d.day); location.hash = "#today"; };

    days.forEach((d, i) => {
      const cx = m.l + slot * i + slot / 2, v = d[key];
      if (v > 0) {
        const top = y(v), r = Math.min(4, bw / 2, (y(0) - top)), x0 = cx - bw / 2;
        const bar = s("path", { class: "bar", d: `M${x0},${y(0)}V${top + r}q0,${-r} ${r},${-r}h${bw - 2 * r}q${r},0 ${r},${r}V${y(0)}z` });
        bars[i] = bar; svg.append(bar);
      }
      if ((days.length - 1 - i) % every === 0) {
        const dd = parseDay(d.day), lab = s("text", { class: "axis", x: cx, y: H - 5, "text-anchor": "middle" });
        lab.textContent = `${dd.getMonth() + 1}/${dd.getDate()}`; svg.append(lab);
      }
      const dd = parseDay(d.day);
      const label = `${dd.toLocaleDateString(locale(), { month: "short", day: "numeric" })}: ${d.meals ? `${fmt(v)} ${unit}` : t("not_logged")}. ${t("open_day")}`;
      const hit = s("rect", { class: "hit", x: m.l + slot * i, y: m.t, width: Math.max(slot, 1), height: ph, tabindex: "0", role: "button", "aria-label": label });
      hit.addEventListener("pointerenter", () => showIdx(i));
      hit.addEventListener("pointerdown", () => showIdx(i));
      hit.addEventListener("focus", () => showIdx(i));
      hit.addEventListener("blur", hide);
      hit.addEventListener("click", () => openDay(d));
      hit.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); openDay(d); } });
      svg.append(hit);
    });
    if (target) svg.append(s("line", { class: "goal", x1: m.l, x2: W - m.r, y1: y(target), y2: y(target), "pointer-events": "none" }));
    svg.addEventListener("pointerleave", hide);
    wrap.append(svg, tip);
  };
  wrap._draw = draw;
  return wrap;
}

function weightChart(weights) {
  const NS = "http://www.w3.org/2000/svg";
  const s = (tag, attrs) => { const el = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v); return el; };
  const pts = weights.slice(-30);
  const latest = pts[pts.length - 1];
  const wrap = h("figure", { class: "card chart c-weight chart--wide" },
    h("figcaption", { class: "chart__head" },
      h("h2", { class: "chart__title" }, h("i", { class: "dot", "aria-hidden": "true" }), t("weight_trend")),
      h("span", { class: "chart__key num" }, `${pts[0].kg.toFixed(1)} → ${latest.kg.toFixed(1)} kg`)));
  const draw = () => {
    wrap.querySelector("svg")?.remove(); wrap.querySelector(".tip")?.remove();
    const W = Math.max(wrap.clientWidth - parseFloat(getComputedStyle(wrap).paddingLeft) * 2, 200), H = 150;
    const m = { l: 40, r: 12, t: 12, b: 22 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
    const vals = pts.map((p) => p.kg);
    const rawMin = Math.min(...vals), rawMax = Math.max(...vals);
    const padV = Math.max((rawMax - rawMin) * 0.25, 0.5);
    const lo = Math.floor((rawMin - padV) * 2) / 2, hi = Math.ceil((rawMax + padV) * 2) / 2;
    const span = Math.max(hi - lo, 1);
    const x = (i) => m.l + (pts.length === 1 ? pw / 2 : (i / (pts.length - 1)) * pw);
    const y = (v) => m.t + ph - ((v - lo) / span) * ph;
    const svg = s("svg", { viewBox: `0 0 ${W} ${H}`, height: H, role: "group", "aria-label": t("weight_trend") });
    for (const v of [lo, (lo + hi) / 2, hi]) {
      svg.append(s("line", { class: "grid", x1: m.l, x2: W - m.r, y1: y(v), y2: y(v) }));
      const lab = s("text", { class: "axis", x: m.l - 6, y: y(v) + 3, "text-anchor": "end" }); lab.textContent = v.toFixed(1); svg.append(lab);
    }
    const lineD = pts.map((p, i) => `${i === 0 ? "M" : "L"}${x(i).toFixed(1)},${y(p.kg).toFixed(1)}`).join(" ");
    const areaD = `${lineD} L${x(pts.length - 1).toFixed(1)},${(m.t + ph).toFixed(1)} L${x(0).toFixed(1)},${(m.t + ph).toFixed(1)} Z`;
    svg.append(s("path", { class: "area", d: areaD }));
    svg.append(s("path", { class: "line", d: lineD }));
    const tip = h("div", { class: "tip", hidden: true });
    const dots = [];
    const showIdx = (i) => {
      const p = pts[i], dd = parseDay(p.day);
      dots.forEach((d, j) => d.classList.toggle("is-hot", j === i));
      tip.replaceChildren(h("b", { class: "num" }, `${p.kg.toFixed(1)} kg`), dd.toLocaleDateString(locale(), { month: "short", day: "numeric" }));
      tip.hidden = false;
      const half = tip.offsetWidth / 2, left = svg.offsetLeft + x(i);
      tip.style.left = `${Math.min(Math.max(left, half + 4), wrap.clientWidth - half - 4)}px`;
      tip.style.top = `${svg.offsetTop - 4}px`;
    };
    const hide = () => { tip.hidden = true; dots.forEach((d) => d.classList.remove("is-hot")); };
    activeChartHiders.add(hide);
    const maxTicks = Math.max(3, Math.floor(pw / 52));
    const every = Math.ceil(pts.length / maxTicks);
    pts.forEach((p, i) => {
      const cx = x(i), cy = y(p.kg);
      const dot = s("circle", { class: "pt", cx, cy, r: 4 });
      dots.push(dot); svg.append(dot);
      if (i === 0 || i === pts.length - 1 || i % every === 0) {
        const dd = parseDay(p.day), lab = s("text", { class: "axis", x: cx, y: H - 5, "text-anchor": "middle" });
        lab.textContent = `${dd.getMonth() + 1}/${dd.getDate()}`; svg.append(lab);
      }
      const dd = parseDay(p.day);
      const hit = s("circle", { class: "hit", cx, cy, r: 14, tabindex: "0", role: "img",
        "aria-label": `${dd.toLocaleDateString(locale(), { month: "short", day: "numeric" })}: ${p.kg.toFixed(1)} kg` });
      hit.addEventListener("pointerenter", () => showIdx(i));
      hit.addEventListener("pointerdown", () => showIdx(i));
      hit.addEventListener("focus", () => showIdx(i));
      hit.addEventListener("blur", hide);
      svg.append(hit);
    });
    svg.addEventListener("pointerleave", hide);
    wrap.append(svg, tip);
  };
  wrap._draw = draw;
  return wrap;
}

function renderRange() {
  $("range").replaceChildren(...[7, 14, 30].map((n) => h("button", { type: "button", "aria-pressed": String(n === state.range),
    onclick: () => { state.range = n; renderRange(); loadTrend(); } }, t(`d${n}`))));
}

function renderTrends() {
  const box = $("trends"), tr = state.trend;
  if (!tr) return;
  activeChartHiders.clear();
  const logged = tr.days.filter((d) => d.meals > 0), tg = tr.targets;
  if (!logged.length) { box.replaceChildren(h("div", { class: "meals__empty" }, h("b", null, t("no_trend")), t("empty_body"))); return; }
  const avg = (k) => logged.reduce((a, d) => a + d[k], 0) / logged.length;
  const stat = (label, value, unit) => h("div", null, h("dt", null, label), h("dd", null, value, " ", h("small", null, unit)));
  const charts = [
    barChart({ days: tr.days, key: "kcal", cls: "c-energy", title: t("energy"), unit: t("kcal"), target: tg && tg.kcal, height: 180, wide: true }),
    ...MACROS.map(([key, name]) => barChart({ days: tr.days, key, cls: `c-${name}`, title: t(name), unit: "g", target: tg && tg[key] })),
    ...(tr.weights && tr.weights.length >= 2 ? [weightChart(tr.weights)] : []),
  ];
  const openRow = (day) => { goDay(day); location.hash = "#today"; };
  const table = h("details", { class: "tablewrap" }, h("summary", null, t("as_table")), h("div", { class: "scroll" },
    h("table", { class: "items" },
      h("thead", null, h("tr", null, [t("date"), t("kcal"), `${t("carbs")} g`, `${t("protein")} g`, `${t("fat")} g`, t("meals_n")].map((x) => h("th", { scope: "col" }, x)))),
      h("tbody", null, [...tr.days].reverse().map((d) => h("tr", { class: "is-link", tabindex: "0", role: "link",
        "aria-label": `${d.day}: ${d.meals ? `${fmt(d.kcal)} ${t("kcal")}` : t("not_logged")}. ${t("open_day")}`,
        onclick: () => openRow(d.day),
        onkeydown: (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); openRow(d.day); } } },
        h("td", { class: "num" }, d.day.slice(5).replace("-", "/")),
        ...["kcal", "carbs_g", "protein_g", "fat_g", "meals"].map((k) => h("td", { class: "num" }, d.meals ? fmt(d[k]) : "–"))))))));
  box.replaceChildren(
    h("dl", { class: "stats" },
      stat(t("avg_kcal"), fmt(avg("kcal")), `${t("kcal")}${t("per_day")}`),
      stat(t("avg_protein"), fmt(avg("protein_g")), `g${t("per_day")}`),
      stat(t("meals_logged"), fmt(logged.reduce((a, d) => a + d.meals, 0)), ""),
      stat(t("days_logged"), `${logged.length}`, `/ ${tr.days.length}`)),
    h("p", { class: "trends__note" }, t("avg_note", logged.length)),
    h("div", { class: "charts" }, charts), table);
  charts.forEach((c) => c._draw());
}

function renderWeek() {
  const box = $("week"), tr = state.trend, w = state.week;
  box.hidden = !tr;
  if (!tr) return;
  const has = tr.days.slice(-7).some((d) => d.meals > 0), busy = !!w && w.status === "analyzing", r = w && w.result;
  const md = (s) => `${+s.slice(5, 7)}/${+s.slice(8)}`;
  const list = (key, cls) => h("ul", { class: cls }, (r[`${key}_${state.lang}`] || []).map((x) => h("li", null, x)));
  const kids = [h("h2", { class: "card__title" }, t("week_title"))];
  if (r) {
    kids.push(h("p", { class: "week__range num" }, `${md(shiftDay(w.end, -6))} – ${md(w.end)}`),
      h("p", { class: "coach__headline" }, h("span", { class: "hl" }, L(r, "headline"))), h("p", null, L(r, "summary")),
      h("div", { class: "coach__cols" },
        h("div", null, h("h3", null, t("patterns")), list("patterns", "fixes")),
        h("div", null, h("h3", null, t("wins")), list("wins"))),
      h("div", { class: "coach__next" }, h("h3", null, t("one_change")), h("p", null, L(r, "change"))));
  } else {
    kids.push(h("p", { class: "lede" }, has ? t("week_lede") : t("week_need")));
  }
  if (w && w.status === "error") kids.push(h("p", { class: "formerr" }, errText(w.error)));
  kids.push(h("div", null, h("button", { class: `btn ${r ? "btn--soft " : ""}btn--sm${busy ? " is-loading" : ""}`, type: "button", disabled: busy || !has, onclick: startWeek },
    busy ? t("week_busy") : r ? t("coach_again") : t("week_cta"))));
  box.replaceChildren(...kids);
}

function watchWeek() {
  clearTimeout(state.weekTimer);
  if (!state.week || state.week.status !== "analyzing") return;
  state.weekTimer = setTimeout(async () => {
    try { state.week = (await api(`/api/week/${today()}`)).week; } catch { /* keep waiting */ }
    renderWeek(); watchWeek();
  }, 2500);
}

async function startWeek() {
  try { state.week = (await api(`/api/week/${today()}/review`, { json: {} })).week; }
  catch (e) { toast(errText(e.message)); }
  renderWeek(); watchWeek();
}

async function loadTrend() {
  try {
    state.trend = await api(`/api/trend?end=${today()}&days=${state.range}`);
    state.week = state.trend.week;
    renderTrends(); renderWeek(); watchWeek();
  } catch (e) { toast(e.message); }
}

// --------------------------------------------------------------------- me
const NUM_FIELDS = ["birth_year", "height_cm", "weight_kg", "body_fat_pct"];

function setFieldErr(key, msg) {
  const errEl = $(`err-${key}`);
  if (errEl) { errEl.textContent = msg || ""; errEl.hidden = !msg; }
}

function renderSegs() {
  const opts = { sex: ["male", "female"], goal: ["lose", "maintain", "gain"] };
  document.querySelectorAll("[data-seg]").forEach((box) => {
    const name = box.dataset.seg;
    box.replaceChildren(...opts[name].map((v) => h("button", { type: "button", "aria-pressed": String(state.form[name] === v),
      onclick: () => { state.form[name] = v; box.classList.remove("is-invalid"); setFieldErr(name, ""); renderSegs(); } }, t(v))));
  });
  const sel = $("p-activity"), cur = sel.value || (state.profile && state.profile.activity) || "light";
  sel.replaceChildren(...["sedentary", "light", "moderate", "active"].map((v) => h("option", { value: v }, t(v))));
  sel.value = cur;
}

function fillProfile() {
  const p = state.profile;
  $("me-grid").classList.toggle("has-profile", !!p);
  if (!p) return;
  for (const k of NUM_FIELDS) $(`p-${k}`).value = p[k] ?? "";
  $("p-activity").value = p.activity; $("p-conditions").value = p.conditions || ""; $("p-preferences").value = p.preferences || "";
  state.form.sex = p.sex; state.form.goal = p.goal;
  renderSegs();
}

function renderTargets() {
  const box = $("targets"), tg = state.targets;
  box.className = "card card--pear targets";
  $("me-grid").classList.toggle("has-profile", !!state.profile);
  if (!tg) { box.replaceChildren(h("h2", { class: "card__title" }, t("targets_title")), h("p", { class: "lede" }, t("targets_empty"))); return; }
  const row = (label, value, cls) => h("div", { class: cls || "" }, h("dt", null, cls ? h("i", { class: "dot", "aria-hidden": "true" }) : null, label), h("dd", { class: "num" }, value));
  box.replaceChildren(...[
    h("h2", { class: "card__title" }, t("targets_title")),
    h("p", { class: "energy__figure", style: "margin-top: var(--space-sm)" }, h("span", { class: "targets__big" }, fmt(tg.kcal)), h("span", { class: "energy__unit" }, t("kcal"))),
    h("dl", null, MACROS.map(([key, name]) => row(t(name), `${fmt(tg[key])} g`, `c-${name}`)),
      row(t("tdee"), `${fmt(tg.tdee)} ${t("kcal")}`), row(t("bmr"), `${fmt(tg.bmr)} ${t("kcal")}`), row(t("bmi"), fmt(tg.bmi, 1)), row(t("age"), fmt(tg.age))),
    tg.kcal_adjust ? h("p", { class: "fine targets__adjust" }, t("adjusted", signed(tg.kcal_adjust)),
      h("button", { class: "linkbtn", type: "button", onclick: () => adjustTarget({ reset: true }) }, t("adjust_reset"))) : null,
    h("p", { class: "fine" }, t("targets_fine")),
  ].filter(Boolean));
}

// Server replies that carry profile + targets + weight state all land here.
function applyBody(out) {
  state.profile = out.profile; state.targets = out.targets;
  if ("check" in out) state.weight = { weights: out.weights, check: out.check };
  $("p-weight_kg").value = out.profile.weight_kg;
  renderTargets(); renderWeight(); loadDay({ quiet: true });
}

async function adjustTarget(body) {
  try { applyBody(await api("/api/targets/adjust", { json: body })); toast(t("wc_applied")); }
  catch (e) { toast(e.message); }
}

async function loadWeight() {
  if (!state.profile) { renderWeight(); return; }
  try { state.weight = await api("/api/weight"); } catch { /* card just shows the entry row */ }
  renderWeight();
}

function renderWeight() {
  const box = $("weight"), c = state.weight && state.weight.check, hist = (state.weight && state.weight.weights) || [], tg = state.targets;
  box.hidden = !state.profile;
  if (box.hidden) return;
  const input = h("input", { type: "number", inputmode: "decimal", min: 20, max: 350, step: "0.1", value: state.profile.weight_kg });
  input.addEventListener("input", () => { input.classList.remove("is-invalid"); input.removeAttribute("aria-invalid"); });
  const btn = h("button", { class: "btn btn--sm", type: "submit" }, t("weight_log"));
  const form = h("form", { class: "weight__form", novalidate: true, onsubmit: async (e) => {
    e.preventDefault();
    const kg = Number(input.value);
    if (!input.value.trim() || !(kg >= 20 && kg <= 350)) { input.classList.add("is-invalid"); input.setAttribute("aria-invalid", "true"); input.focus(); return; }
    btn.classList.add("is-loading"); btn.disabled = true;
    try { applyBody(await api("/api/weight", { json: { kg } })); celebrate(); toast(t("weight_logged")); }
    catch (err) { toast(err.message); btn.classList.remove("is-loading"); btn.disabled = false; }
  } }, h("label", { class: "field" }, h("span", { class: "field__label" }, t("weight_today")), input), btn);
  const kids = [h("h2", { class: "card__title" }, t("weight_title")), h("p", { class: "lede" }, t("weight_lede")), form];
  if (c && c.status === "need_data") kids.push(h("p", { class: "weight__read" }, t("wc_need", c.weigh_ins, c.need_weigh_ins, c.need_days)));
  else if (c && tg) {
    const say = {
      on_track: () => t("wc_on_track"),
      need_diary: () => t("wc_diary", c.logged_days, c.window_days),
      over_target: () => t("wc_over", fmt(c.avg_kcal), fmt(tg.kcal)),
      under_target: () => t("wc_under", fmt(c.avg_kcal), fmt(tg.kcal)),
      adjust: () => t(c.delta < 0 ? "wc_down" : "wc_up", fmt(Math.abs(c.delta)), fmt(c.new_kcal), signed(c.aim_kg_per_week, 2)),
    }[c.status];
    kids.push(h("p", { class: "weight__read" }, h("b", { class: "num" }, t("wc_trend", c.from_kg.toFixed(1), c.to_kg.toFixed(1), signed(c.kg_per_week, 2))), " ", say()));
    if (c.status === "adjust") kids.push(h("div", null, h("button", { class: "btn btn--sm", type: "button", onclick: () => adjustTarget({ delta: c.delta }) }, t("wc_apply"))));
  }
  if (hist.length) {
    kids.push(h("div", { class: "weight__hist", "aria-label": t("weight_recent") },
      hist.slice(-6).reverse().map((w) => h("span", { class: "weight__pill num" }, `${w.day.slice(5).replace("-", "/")} `, h("b", null, `${w.kg.toFixed(1)} kg`)))));
  }
  box.replaceChildren(...kids);
}

async function saveProfile(e) {
  e.preventDefault();
  const btn = $("profile-save"), err = $("profile-err"), body = {};
  let firstBad = null;
  for (const k of NUM_FIELDS) {
    const el = $(`p-${k}`), raw = el.value.trim(), ok = raw === "" ? k === "body_fat_pct" : el.checkValidity();
    el.classList.toggle("is-invalid", !ok);
    !ok ? el.setAttribute("aria-invalid", "true") : el.removeAttribute("aria-invalid");
    setFieldErr(k, ok ? "" : raw === "" ? t("err_required") : t("err_range", el.min, el.max));
    if (!ok && !firstBad) firstBad = el;
    body[k] = raw === "" ? null : Number(raw);
  }
  for (const k of ["sex", "goal"]) {
    const ok = !!state.form[k], seg = document.querySelector(`[data-seg="${k}"]`);
    seg.classList.toggle("is-invalid", !ok);
    setFieldErr(k, ok ? "" : t("err_choose"));
    if (!ok && !firstBad) firstBad = seg.querySelector("button");
    body[k] = state.form[k];
  }
  body.activity = $("p-activity").value; body.conditions = $("p-conditions").value.trim(); body.preferences = $("p-preferences").value.trim();
  err.hidden = !firstBad; err.textContent = firstBad ? t("fix_fields") : "";
  if (firstBad) {
    btn.classList.remove("is-error"); void btn.offsetWidth; btn.classList.add("is-error");
    firstBad.focus();
    return;
  }
  btn.classList.add("is-loading"); btn.disabled = true;
  try {
    const out = await api("/api/profile", { method: "PUT", json: body });
    applyBody(out); celebrate(); toast(t("saved")); loadWeight();
  } catch (e2) { err.hidden = false; err.textContent = e2.message; err.focus(); }
  finally { btn.classList.remove("is-loading"); btn.disabled = false; }
}

// ------------------------------------------------------------------ shell
function applyLang() {
  document.documentElement.lang = state.lang === "zh" ? "zh-Hant" : "en";
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-ph]").forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => { el.setAttribute("aria-label", t(el.dataset.i18nAria)); });
  $("lang").textContent = t("lang_other");
  $("lang").setAttribute("aria-label", state.lang === "zh" ? "Switch to English" : "切換為中文");
  applyTheme();
  setType(state.mealType || guessType()); renderSegs(); renderRange(); renderTargets(); renderWeight(); renderToday(); renderTrends(); renderWeek(); renderMode(); renderPhotos(); renderQuickLog(); renderBatchMode(); renderBatch();
}

function route() {
  const view = ["today", "log", "trends", "me"].includes(location.hash.slice(1)) ? location.hash.slice(1) : "today";
  state.view = view;
  for (const v of ["today", "log", "trends", "me"]) $(`view-${v}`).hidden = v !== view;
  document.querySelectorAll(".tab").forEach((a) => a.dataset.tab === view ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  if (view === "trends") loadTrend();
  if (view === "today") { loadDay({ quiet: true }); loadFavs(); renderQuickLog(); }
  if (view === "log") { renderBatchMode(); renderBatch(); }
  if (view === "me") loadWeight();
  window.scrollTo(0, 0);
}

async function boot() {
  $("app-ver").textContent = APP_VERSION;
  $("app-ver").setAttribute("aria-label", `Version ${APP_VERSION.slice(1)}`);
  $("theme").addEventListener("click", () => {
    state.theme = isDark() ? "light" : "dark";
    store.set("dietcoach.theme", state.theme);
    applyTheme();
  });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { if (state.theme === "auto") applyTheme(); });
  $("lang").addEventListener("click", () => { state.lang = state.lang === "zh" ? "en" : "zh"; store.set("dietcoach.lang", state.lang); applyLang(); });
  $("day-prev").addEventListener("click", () => goDay(shiftDay(state.day, -1)));
  $("day-next").addEventListener("click", () => goDay(shiftDay(state.day, 1)));
  $("day-today").addEventListener("click", () => goDay(today()));
  $("meals-merge").addEventListener("click", () => {
    state.merging = !state.merging;
    state.mergeIds.clear();
    if (state.merging) { state.open.clear(); state.fixing.clear(); state.editing.clear(); }
    renderMergeBar(); renderMeals();
  });
  $("day-pick").addEventListener("click", (e) => { try { e.target.showPicker?.(); } catch {} });
  $("day-pick").addEventListener("change", (e) => {
    const day = e.target.value;
    if (!day || day > today()) { e.target.value = state.day; return; }
    if (day !== state.day) goDay(day);
  });

  // Quick log + single-meal composer on Today
  $("quick-photo").addEventListener("change", (e) => addPhotos(e.target.files));
  $("quick-label").addEventListener("click", () => openComposer("label"));
  $("quick-text").addEventListener("click", () => openComposer("text"));
  $("quick-favs").addEventListener("click", () => { state.favsOpen = !state.favsOpen; renderFavs(); });
  $("composer-close").addEventListener("click", closeComposer);
  $("move-to-batch").addEventListener("click", moveToBatch);

  $("photo").addEventListener("change", (e) => addPhotos(e.target.files));
  $("photo-clear").addEventListener("click", () => clearPhotos());
  const wireDrop = (el, onFiles) => {
    ["dragenter", "dragover"].forEach((ev) => el.addEventListener(ev, (e) => { e.preventDefault(); el.classList.add("is-drag"); }));
    ["dragleave", "dragend"].forEach((ev) => el.addEventListener(ev, () => el.classList.remove("is-drag")));
    el.addEventListener("drop", (e) => {
      e.preventDefault(); el.classList.remove("is-drag");
      if (e.dataTransfer?.files?.length) onFiles(e.dataTransfer.files);
    });
  };
  wireDrop($("quick-drop"), (files) => addPhotos(files));
  wireDrop($("drop"), (files) => addPhotos(files));

  // Batch upload on #log
  $("batch-photo").addEventListener("change", (e) => addBatchPhotos(e.target.files));
  $("batch-clear").addEventListener("click", () => clearBatchPhotos());
  wireDrop($("batch-drop"), (files) => addBatchPhotos(files));
  $("batch-form").addEventListener("submit", submitBatchForm);
  $("batch-date").value = today(); $("batch-date").max = today();
  $("batch-time").value = nowTime();
  $("batch-date").addEventListener("change", (e) => {
    if (!e.target.value || e.target.value > today()) e.target.value = today();
    renderBatch();
  });

  // Clipboard paste works on both Today (single meal) and Batch (#log)
  document.addEventListener("paste", (e) => {
    const imgs = [...(e.clipboardData?.items || [])].filter((it) => it.type.startsWith("image/")).map((it) => it.getAsFile()).filter(Boolean);
    if (!imgs.length) return;
    if (state.view === "today") { e.preventDefault(); addPhotos(imgs); }
    else if (state.view === "log") { e.preventDefault(); addBatchPhotos(imgs); }
  });

  // Dismiss chart tooltips when tapping outside a chart on touchscreens
  document.addEventListener("pointerdown", (e) => {
    if (!e.target.closest?.(".chart")) activeChartHiders.forEach((fn) => fn());
  });

  // Lightbox controls + keyboard arrows
  const dlg = $("lightbox");
  $("lightbox-close").addEventListener("click", () => dlg.close());
  $("lightbox-prev").addEventListener("click", () => stepLightbox(-1));
  $("lightbox-next").addEventListener("click", () => stepLightbox(1));
  dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") { e.preventDefault(); stepLightbox(-1); }
    else if (e.key === "ArrowRight") { e.preventDefault(); stepLightbox(1); }
  });

  $("share-custom").addEventListener("input", (e) => {
    const n = parseInt(e.target.value, 10);
    if (n >= 2 && n <= 20) { state.sharedBy = n; renderPhotos(); }
  });

  $("note").addEventListener("input", () => composerError(""));
  $("time").addEventListener("change", (e) => { if (!state.typeTouched && e.target.value) setType(guessType(e.target.value)); });
  $("composer").addEventListener("submit", submitMeal);
  $("profile").addEventListener("submit", saveProfile);
  $("profile").addEventListener("input", (e) => {
    e.target.classList.remove("is-invalid");
    e.target.removeAttribute("aria-invalid");
    if (e.target.id?.startsWith("p-")) setFieldErr(e.target.id.slice(2), "");
  });
  addEventListener("hashchange", route);
  let resizeTimer;
  addEventListener("resize", () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => { if (state.view === "trends") renderTrends(); }, 150); });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) return;
    if (state.lastSeenToday !== today()) { state.lastSeenToday = today(); goDay(today()); }
    else if (state.view === "today") loadDay({ quiet: true });
  });
  state.lastSeenToday = today();
  $("time").value = nowTime(); $("date").value = state.day; $("date").max = today();
  $("date").addEventListener("change", (e) => {
    const day = e.target.value;
    if (!day || day > today()) { e.target.value = state.day; return; }
    if (day !== state.day) goDay(day, $("time").value);
  });
  applyLang();
  try { const p = await api("/api/profile"); state.profile = p.profile; state.targets = p.targets; fillProfile(); renderTargets(); renderWeight(); }
  catch (e) { toast(e.message); }
  route();
}

boot();
