"""Builds the home, AI goal planner, FAQ, help and cookie pages in every language, and the sitemap.

Run from the repo root:  python tools/make_pages.py

- home-src/<lang>.html is the home page's <main> content; help-src/<lang>.html
  and cookies-src/<lang>.html are the help and cookie pages' bodies (inside
  .legal__body). Edit those, never the generated index.html / help.html /
  cookies.html files (English at the root, the others in /<lang>/).
- The cookie banner's words are in COOKIES below. The hand-made pages (privacy,
  terms, press) get the English banner too, between their CONSENT comments.
- This script adds the shared head (canonical, hreflang alternates for every
  language plus x-default, Open Graph, and on the home page the
  SoftwareApplication data), the header with the globe language menu, the
  footer and the scripts, and writes sitemap.xml.
- Section anchors (#why, #templates…, and the help's #getting-started, #dates…)
  are the same in every language and never translated: the app opens the help
  page in its own language and may link to a section. The script fails if a
  language's anchors differ from English's.
- English pages carry a small redirect: a visitor arriving from outside the
  site whose browser's first language is one of the others goes to that
  language's page, keeping the query (campaign tags), the #section and, as
  ?from=, the host of the site or search engine that sent the visitor.
  ?lang=en stops it. It reads the browser's language and the referrer and
  stores nothing. Search engines crawl in English and aren't redirected.
- ai-goal-planner-src/<lang>.html and faq-src/<lang>.html are whole <main>s too,
  served at /ai-goal-planner/ and /faq/ (/<lang>/ai-goal-planner/, /<lang>/faq/);
  their titles and descriptions are in PAGES below.
- One Spanish (Latin America's) and one Portuguese (Brazil's), for every
  country, as in the app. hreflang "es" and "pt" so every search finds them.
"""
import html as htmllib, io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAY = 'https://play.google.com/store/apps/details?id=com.zayvori.workflow'
# No country in the path, so Apple opens each visitor's own storefront.
APPSTORE = 'https://apps.apple.com/app/zayvori-next-step-to-do-list/id6843317455'
SITE = 'https://zayvori.com'
# When each kind of page last changed, for the sitemap
UPDATED = {'home': '2027-01-01', 'ai-goal-planner': '2027-01-01', 'faq': '2027-01-01', 'help': '2027-01-01', 'cookies': '2027-01-01'}
FILES = {'home': 'index.html', 'ai-goal-planner': 'ai-goal-planner/index.html', 'faq': 'faq/index.html', 'help': 'help.html', 'cookies': 'cookies.html'}
WHOLE = ('home', 'ai-goal-planner', 'faq')  # the source is the whole <main>, and the menu has every link
HAND_MADE = ('privacy.html', 'terms.html', 'press.html')

# code, folder, html lang, hreflang, og:locale, name in itself, menu code
LANGS = [
    ('en', '', 'en', 'en', 'en_US', 'English', 'EN'),
    ('es', 'es', 'es-419', 'es', 'es_LA', 'Español', 'ES'),
    ('pt', 'pt', 'pt-BR', 'pt', 'pt_BR', 'Português', 'PT'),
    ('fr', 'fr', 'fr', 'fr', 'fr_FR', 'Français', 'FR'),
    ('de', 'de', 'de', 'de', 'de_DE', 'Deutsch', 'DE'),
    ('it', 'it', 'it', 'it', 'it_IT', 'Italiano', 'IT'),
    ('id', 'id', 'id', 'id', 'id_ID', 'Bahasa Indonesia', 'ID'),
    ('ja', 'ja', 'ja', 'ja', 'ja_JP', '日本語', 'JA'),
    ('ko', 'ko', 'ko', 'ko', 'ko_KR', '한국어', 'KO'),
    ('zh-hant', 'zh-hant', 'zh-Hant', 'zh-Hant', 'zh_TW', '繁體中文', '繁'),
]

C = {
    'en': dict(
        why='Why Zayvori', templates='Templates', describe='Describe it', premium='Premium', help='Help', faq='FAQ', planner='AI goal planner', download='Download',
        privacy='Privacy policy', terms='Terms of use', press='Press', home='Zayvori — home', menu='Open menu', language='Language',
        home_title='Zayvori goal planner: big goals start with a next step',
        home_desc='Turn a goal into a plan you can follow: the steps, what waits for what, and your next step today. Your first AI plan is free. iPhone and Android.',
        og_desc='Turn a goal into a plan you can follow, and see the next step you can take today. Free on the App Store and Google Play.',
        ld_desc='A goal planner and next-step task manager: turn a personal goal into an actionable plan, with tasks that wait for others or run side by side, so you see what you can do today. Plan by hand, or have AI draft the steps. No account, works offline, and your plans are stored on your phone.',
        help_title='Help and guide — Zayvori', help_desc='How Zayvori works: plans, Today, the map, due dates and reminders, templates, repeating plans, the widget and backups.',
        help_eyebrow='Help', help_h1='How Zayvori works', help_sub='A short guide to the parts worth knowing about.'),
    'es': dict(
        why='Por qué Zayvori', templates='Plantillas', describe='Descríbelo', premium='Premium', help='Ayuda', faq='Preguntas', planner='Planificador de metas con IA', download='Descargar',
        privacy='Privacidad (en inglés)', terms='Términos (en inglés)', press='Prensa (en inglés)', home='Zayvori — inicio', menu='Abrir menú', language='Idioma',
        home_title='Zayvori, planificador de metas: empieza con el próximo paso',
        home_desc='Convierte una meta en un plan que puedes seguir: los pasos, qué espera a qué y tu próximo paso hoy. Tu primer plan con IA es gratis. iPhone y Android.',
        og_desc='Convierte una meta en un plan que puedes seguir y ve el próximo paso que puedes dar hoy. Gratis en el App Store y Google Play.',
        ld_desc='Un planificador de metas y gestor de tareas: convierte una meta personal en un plan de acción, con tareas que esperan a otras o van en paralelo, para que veas lo que puedes hacer hoy. Planifica a mano o deja que la IA prepare los pasos. Sin cuenta, funciona sin conexión y tus planes se guardan en tu teléfono.',
        help_title='Ayuda y guía — Zayvori', help_desc='Cómo funciona Zayvori: planes, Hoy, el mapa, fechas límite y recordatorios, plantillas, planes que se repiten, el widget y las copias de seguridad.',
        help_eyebrow='Ayuda', help_h1='Cómo funciona Zayvori', help_sub='Una guía breve de lo que vale la pena saber.'),
    'pt': dict(
        why='Por que o Zayvori', templates='Modelos', describe='Descreva', premium='Premium', help='Ajuda', faq='Perguntas', planner='Planejador de metas com IA', download='Baixar',
        privacy='Privacidade (em inglês)', terms='Termos (em inglês)', press='Imprensa (em inglês)', home='Zayvori — início', menu='Abrir menu', language='Idioma',
        home_title='Zayvori, planejador de metas: comece pelo próximo passo',
        home_desc='Transforme uma meta em um plano que dá para seguir: os passos, o que espera pelo quê e seu próximo passo hoje. Seu primeiro plano com IA é grátis. iPhone e Android.',
        og_desc='Transforme uma meta em um plano que dá para seguir e veja o próximo passo que você pode dar hoje. Grátis na App Store e no Google Play.',
        ld_desc='Um planejador de metas e gerenciador de tarefas: transforme uma meta pessoal em um plano de ação, com tarefas que esperam por outras ou andam lado a lado, para ver o que dá para fazer hoje. Planeje à mão ou deixe a IA montar os passos. Sem conta, funciona off-line e seus planos ficam guardados no seu celular.',
        help_title='Ajuda e guia — Zayvori', help_desc='Como o Zayvori funciona: planos, Hoje, o mapa, prazos e lembretes, modelos, planos que se repetem, o widget e os backups.',
        help_eyebrow='Ajuda', help_h1='Como o Zayvori funciona', help_sub='Um guia rápido do que vale a pena saber.'),
    'fr': dict(
        why='Pourquoi Zayvori', templates='Modèles', describe='Décrivez-le', premium='Premium', help='Aide', faq='FAQ', planner='Planificateur d’objectifs avec l’IA', download='Télécharger',
        privacy='Confidentialité (en anglais)', terms='Conditions (en anglais)', press='Presse (en anglais)', home='Zayvori — accueil', menu='Ouvrir le menu', language='Langue',
        home_title='Zayvori, planificateur d’objectifs : la prochaine étape d’abord',
        home_desc='Transformez un objectif en un plan à suivre : les étapes, ce qui attend quoi et votre prochaine étape du jour. Premier plan avec l’IA gratuit. iPhone et Android.',
        og_desc='Transformez un objectif en un plan à suivre et voyez la prochaine étape que vous pouvez faire aujourd’hui. Gratuit sur l’App Store et Google Play.',
        ld_desc='Un planificateur d’objectifs et gestionnaire de tâches : transformez un objectif personnel en plan d’action, avec des tâches qui en attendent d’autres ou avancent en parallèle, pour voir ce que vous pouvez faire aujourd’hui. Planifiez à la main ou laissez l’IA rédiger les étapes. Sans compte, hors ligne, et vos plans sont enregistrés sur votre téléphone.',
        help_title='Aide et guide — Zayvori', help_desc='Comment fonctionne Zayvori : plans, Aujourd’hui, la carte, échéances et rappels, modèles, plans répétés, le widget et les sauvegardes.',
        help_eyebrow='Aide', help_h1='Comment fonctionne Zayvori', help_sub='Un petit guide de ce qui vaut la peine d’être connu.'),
    'de': dict(
        why='Warum Zayvori', templates='Vorlagen', describe='Beschreib es', premium='Premium', help='Hilfe', faq='FAQ', planner='KI-Zielplaner', download='Herunterladen',
        privacy='Datenschutz (Englisch)', terms='Nutzungsbedingungen (Englisch)', press='Presse (Englisch)', home='Zayvori — Startseite', menu='Menü öffnen', language='Sprache',
        home_title='Zayvori Zielplaner: Große Ziele beginnen mit dem nächsten Schritt',
        home_desc='Mach aus einem Ziel einen Plan, dem du folgen kannst: die Schritte, was worauf wartet und dein nächster Schritt heute. Erster KI-Plan kostenlos. iPhone und Android.',
        og_desc='Mach aus einem Ziel einen Plan, dem du folgen kannst, und sieh den nächsten Schritt für heute. Kostenlos im App Store und bei Google Play.',
        ld_desc='Ein Zielplaner und Aufgabenmanager: Mach aus einem persönlichen Ziel einen umsetzbaren Plan, mit Aufgaben, die auf andere warten oder parallel laufen, damit du siehst, was du heute tun kannst. Plane von Hand oder lass die KI die Schritte entwerfen. Kein Konto, funktioniert offline, und deine Pläne sind auf deinem Handy gespeichert.',
        help_title='Hilfe und Anleitung — Zayvori', help_desc='So funktioniert Zayvori: Pläne, Heute, die Karte, Fälligkeiten und Erinnerungen, Vorlagen, wiederkehrende Pläne, das Widget und Sicherungen.',
        help_eyebrow='Hilfe', help_h1='So funktioniert Zayvori', help_sub='Eine kurze Anleitung zu allem, was wissenswert ist.'),
    'it': dict(
        why='Perché Zayvori', templates='Modelli', describe='Descrivilo', premium='Premium', help='Aiuto', faq='Domande', planner='Pianificatore di obiettivi con l’IA', download='Scarica',
        privacy='Privacy (in inglese)', terms='Condizioni (in inglese)', press='Stampa (in inglese)', home='Zayvori — home', menu='Apri il menu', language='Lingua',
        home_title='Zayvori, app per obiettivi: inizia dal prossimo passo',
        home_desc='Trasforma un obiettivo in un piano da seguire: i passi, cosa aspetta cosa e il tuo prossimo passo oggi. Il primo piano con l’IA è gratis. iPhone e Android.',
        og_desc='Trasforma un obiettivo in un piano da seguire e vedi il prossimo passo che puoi fare oggi. Gratis su App Store e Google Play.',
        ld_desc='Un’app per pianificare obiettivi e gestire attività: trasforma un obiettivo personale in un piano concreto, con attività che ne aspettano altre o procedono in parallelo, così vedi cosa puoi fare oggi. Pianifica a mano o lascia che l’IA prepari i passi. Senza account, funziona offline e i tuoi piani sono salvati sul telefono.',
        help_title='Aiuto e guida — Zayvori', help_desc='Come funziona Zayvori: piani, Oggi, la mappa, scadenze e promemoria, modelli, piani che si ripetono, il widget e i backup.',
        help_eyebrow='Aiuto', help_h1='Come funziona Zayvori', help_sub='Una breve guida a ciò che vale la pena sapere.'),
    'id': dict(
        why='Kenapa Zayvori', templates='Template', describe='Jelaskan', premium='Premium', help='Bantuan', faq='Tanya jawab', planner='Perencana tujuan dengan AI', download='Unduh',
        privacy='Privasi (bahasa Inggris)', terms='Ketentuan (bahasa Inggris)', press='Pers (bahasa Inggris)', home='Zayvori — beranda', menu='Buka menu', language='Bahasa',
        home_title='Zayvori, perencana tujuan: mulai dari langkah berikutnya',
        home_desc='Ubah tujuan menjadi rencana yang bisa diikuti: langkah-langkahnya, apa menunggu apa, dan langkah berikutnya hari ini. Rencana AI pertama gratis. iPhone dan Android.',
        og_desc='Ubah tujuan menjadi rencana yang bisa diikuti, dan lihat langkah berikutnya untuk hari ini. Gratis di App Store dan Google Play.',
        ld_desc='Perencana tujuan dan pengelola tugas: ubah tujuan pribadi menjadi rencana yang bisa dijalankan, dengan tugas yang menunggu tugas lain atau berjalan berdampingan, jadi Anda melihat apa yang bisa dikerjakan hari ini. Rencanakan sendiri, atau biarkan AI menyusun langkahnya. Tanpa akun, bisa offline, dan rencana Anda tersimpan di ponsel.',
        help_title='Bantuan dan panduan — Zayvori', help_desc='Cara kerja Zayvori: rencana, Hari ini, peta, jatuh tempo dan pengingat, template, rencana berulang, widget, dan cadangan.',
        help_eyebrow='Bantuan', help_h1='Cara kerja Zayvori', help_sub='Panduan singkat tentang hal-hal yang perlu diketahui.'),
    'ja': dict(
        why='Zayvori の特長', templates='テンプレート', describe='ことばで作成', premium='Premium', help='ヘルプ', faq='よくある質問', planner='AI目標プランナー', download='ダウンロード',
        privacy='プライバシーポリシー（英語）', terms='利用規約（英語）', press='プレス向け資料（英語）', home='Zayvori — ホーム', menu='メニューを開く', language='言語',
        home_title='Zayvori — 目標を計画するアプリ。大きな目標も、次の一歩から',
        home_desc='目標を、実行できるプランに。必要なステップ、何が何を待つか、今日の次の一歩がわかります。最初のAIプランは無料。iPhone と Android で。',
        og_desc='目標を実行できるプランに変えて、今日できる次の一歩がわかるアプリ。App Store と Google Play で無料。',
        ld_desc='目標の計画とタスク管理のアプリ。個人の目標を実行できるプランに変え、ほかを待つタスクや並行するタスクを扱い、今日できることを表示します。自分で計画することも、AIにステップを下書きしてもらうこともできます。アカウント不要、オフラインで使え、プランは端末に保存されます。',
        help_title='ヘルプとガイド — Zayvori', help_desc='Zayvori の使い方：プラン、今日、マップ、期限とリマインダー、テンプレート、繰り返すプラン、ウィジェット、バックアップ。',
        help_eyebrow='ヘルプ', help_h1='Zayvori の使い方', help_sub='知っておきたいポイントの簡単なガイドです。'),
    'ko': dict(
        why='왜 Zayvori인가요', templates='템플릿', describe='말로 만들기', premium='Premium', help='도움말', faq='자주 묻는 질문', planner='AI 목표 플래너', download='다운로드',
        privacy='개인정보처리방침(영어)', terms='이용약관(영어)', press='보도 자료(영어)', home='Zayvori — 홈', menu='메뉴 열기', language='언어',
        home_title='Zayvori 목표 플래너 — 큰 목표도 다음 한 걸음부터',
        home_desc='목표를 따라갈 수 있는 플랜으로. 필요한 단계, 무엇이 무엇을 기다리는지, 오늘의 다음 단계까지 보여 줘요. 첫 AI 플랜은 무료. iPhone과 Android.',
        og_desc='목표를 따라갈 수 있는 플랜으로 바꾸고, 오늘 할 수 있는 다음 단계를 확인하세요. App Store와 Google Play에서 무료.',
        ld_desc='목표 플래너이자 할 일 관리 앱: 개인 목표를 실행할 수 있는 플랜으로 바꾸고, 다른 작업을 기다리거나 나란히 진행되는 작업을 다뤄 오늘 할 수 있는 일을 보여 줘요. 직접 계획하거나 AI에게 단계 초안을 맡기세요. 계정 필요 없음, 오프라인 사용, 플랜은 휴대전화에 저장돼요.',
        help_title='도움말과 안내 — Zayvori', help_desc='Zayvori 사용법: 플랜, 오늘, 지도, 마감일과 알림, 템플릿, 반복하는 플랜, 위젯, 백업.',
        help_eyebrow='도움말', help_h1='Zayvori 사용법', help_sub='알아 두면 좋은 내용을 짧게 정리했어요.'),
    'zh-hant': dict(
        why='為什麼選 Zayvori', templates='範本', describe='描述建立', premium='Premium', help='說明', faq='常見問題', planner='AI 目標規劃工具', download='下載',
        privacy='隱私權政策（英文）', terms='使用條款（英文）', press='媒體資料（英文）', home='Zayvori — 首頁', menu='開啟選單', language='語言',
        home_title='Zayvori 目標規劃 App — 大目標，從下一步開始',
        home_desc='把目標變成可以照著走的計畫：有哪些步驟、哪些要等哪些，以及今天的下一步。第一份 AI 計畫免費。iPhone 和 Android 都能用。',
        og_desc='把目標變成可以照著走的計畫，看到今天能做的下一步。在 App Store 和 Google Play 免費下載。',
        ld_desc='目標規劃與任務管理 App：把個人目標變成可執行的計畫，任務可以等待其他任務或並行進行，讓你看到今天能做的事。可以自己規劃，也可以讓 AI 擬出步驟。不需帳號、離線可用，計畫儲存在你的手機。',
        help_title='說明與指南 — Zayvori', help_desc='Zayvori 的使用方式：計畫、今天、地圖、期限和提醒、範本、重複的計畫、小工具和備份。',
        help_eyebrow='說明', help_h1='Zayvori 如何運作', help_sub='值得知道的重點，簡短說明。'),
}

# Title and description of the pages that have no other words in C
PAGES = {
    'ai-goal-planner': {
        'en': ('AI goal planner: turn a goal into a plan | Zayvori',
            'Describe a goal and AI drafts the plan: the steps, what waits for what, and your next step today. Your first AI plan is free. iPhone and Android.'),
        'es': ('Planificador de metas con IA: de una meta a un plan | Zayvori',
            'Describe una meta y la IA prepara el plan: los pasos, qué espera a qué y tu próximo paso hoy. Tu primer plan con IA es gratis. iPhone y Android.'),
        'pt': ('Planejador de metas com IA: de uma meta a um plano | Zayvori',
            'Descreva uma meta e a IA monta o plano: os passos, o que espera pelo quê e seu próximo passo hoje. Seu primeiro plano com IA é grátis. iPhone e Android.'),
        'fr': ('Planificateur d’objectifs avec l’IA&#8239;: un objectif, un plan | Zayvori',
            'Décrivez un objectif et l’IA rédige le plan&#8239;: les étapes, ce qui attend quoi et votre prochaine étape du jour. Premier plan avec l’IA gratuit. iPhone et Android.'),
        'de': ('KI-Zielplaner: aus einem Ziel wird ein Plan | Zayvori',
            'Beschreib ein Ziel, und die KI entwirft den Plan: die Schritte, was worauf wartet und dein nächster Schritt heute. Erster KI-Plan kostenlos. iPhone und Android.'),
        'it': ('Pianificatore di obiettivi con l’IA: da obiettivo a piano | Zayvori',
            'Descrivi un obiettivo e l’IA prepara il piano: i passi, cosa aspetta cosa e il tuo prossimo passo oggi. Il primo piano con l’IA è gratis. iPhone e Android.'),
        'id': ('Perencana tujuan dengan AI: dari tujuan jadi rencana | Zayvori',
            'Jelaskan sebuah tujuan dan AI menyusun rencananya: langkahnya, apa menunggu apa, dan langkah Anda hari ini. Rencana AI pertama gratis. iPhone dan Android.'),
        'ja': ('AI目標プランナー：目標を実行できるプランに | Zayvori',
            '目標をことばで伝えると、AIがプランを下書き。必要なステップ、何が何を待つか、今日の次の一歩がわかります。最初のAIプランは無料。iPhone・Android対応。'),
        'ko': ('AI 목표 플래너: 목표를 플랜으로 | Zayvori',
            '목표를 설명하면 AI가 플랜 초안을 만들어요. 필요한 단계, 무엇이 무엇을 기다리는지, 오늘 할 다음 단계까지. 첫 AI 플랜은 무료. iPhone과 Android.'),
        'zh-hant': ('AI 目標規劃工具：把目標變成計畫 | Zayvori',
            '描述一個目標，AI 就會擬出計畫：有哪些步驟、哪些要等哪些，以及你今天的下一步。第一份 AI 計畫免費。支援 iPhone 和 Android。'),
    },
    'faq': {
        'en': ('Zayvori FAQ: AI, price, privacy and devices',
            'Short answers about Zayvori: what’s free, what AI does and what it’s sent, which devices it runs on, and how to keep a copy of your plans.'),
        'es': ('Preguntas sobre Zayvori: IA, precio, privacidad y dispositivos',
            'Respuestas breves sobre Zayvori: qué es gratis, qué hace la IA y qué se le envía, en qué dispositivos funciona y cómo guardar una copia de tus planes.'),
        'pt': ('Perguntas sobre o Zayvori: IA, preço, privacidade e aparelhos',
            'Respostas curtas sobre o Zayvori: o que é grátis, o que a IA faz e o que é enviado a ela, em quais aparelhos funciona e como guardar uma cópia dos seus planos.'),
        'fr': ('FAQ Zayvori&#8239;: IA, prix, confidentialité et appareils',
            'Des réponses courtes sur Zayvori&#8239;: ce qui est gratuit, ce que fait l’IA et ce qui lui est envoyé, les appareils compatibles et comment garder une copie de vos plans.'),
        'de': ('Zayvori FAQ: KI, Preis, Datenschutz und Geräte',
            'Kurze Antworten zu Zayvori: was kostenlos ist, was die KI macht und was sie bekommt, auf welchen Geräten es läuft und wie du deine Pläne sicherst.'),
        'it': ('Domande su Zayvori: IA, prezzo, privacy e dispositivi',
            'Risposte brevi su Zayvori: cosa è gratis, cosa fa l’IA e cosa le viene inviato, su quali dispositivi funziona e come conservare una copia dei tuoi piani.'),
        'id': ('Tanya jawab Zayvori: AI, harga, privasi, dan perangkat',
            'Jawaban singkat tentang Zayvori: apa yang gratis, apa yang dikerjakan AI dan apa yang dikirim, perangkat yang didukung, dan cara menyimpan salinan rencana Anda.'),
        'ja': ('Zayvori のよくある質問：AI、料金、プライバシー、対応機種',
            'Zayvori についての短い答え。無料でできること、AIがすることと送信される内容、対応する端末、プランのコピーを残す方法。'),
        'ko': ('Zayvori 자주 묻는 질문: AI, 가격, 개인정보, 기기',
            'Zayvori에 대한 짧은 답변: 무엇이 무료인지, AI가 무엇을 하고 무엇이 전송되는지, 어떤 기기에서 쓸 수 있는지, 플랜 사본을 보관하는 방법까지.'),
        'zh-hant': ('Zayvori 常見問題：AI、價格、隱私與裝置',
            '關於 Zayvori 的簡短解答：哪些免費、AI 會做什麼、會傳送哪些內容、支援哪些裝置，以及如何保留計畫的副本。'),
    },
}

# The cookie page, and the cookie banner on every page (analytics.js shows it; hidden without scripts).
COOKIES = {
    'en': dict(
        title='Cookies and website statistics — Zayvori',
        desc='What zayvori.com counts, which cookies it sets if you accept them, and how to change your choice.',
        h1='Cookies and website statistics',
        sub='What this website counts, and your choice.',
        text='May we use Google Analytics cookies to see where visits and store clicks come from?',
        more='Details',
        reject='Reject',
        accept='Accept',
        accepted='Your choice now: accepted.',
        rejected='Your choice now: rejected.',
        label='Cookie choice',
        settings='Cookie settings',
    ),
    'es': dict(
        title='Cookies y estadísticas del sitio — Zayvori',
        desc='Qué cuenta zayvori.com, qué cookies usa si las aceptas y cómo cambiar tu elección.',
        h1='Cookies y estadísticas del sitio',
        sub='Qué cuenta este sitio web, y tu elección.',
        text='¿Nos permites usar cookies de Google Analytics para ver de dónde vienen las visitas y los clics a las tiendas?',
        more='Detalles',
        reject='Rechazar',
        accept='Aceptar',
        accepted='Tu elección actual: aceptadas.',
        rejected='Tu elección actual: rechazadas.',
        label='Elección de cookies',
        settings='Configurar cookies',
    ),
    'pt': dict(
        title='Cookies e estatísticas do site — Zayvori',
        desc='O que o zayvori.com conta, quais cookies usa se você aceitar e como mudar sua escolha.',
        h1='Cookies e estatísticas do site',
        sub='O que este site conta, e a sua escolha.',
        text='Podemos usar cookies do Google Analytics para ver de onde vêm as visitas e os cliques nas lojas?',
        more='Detalhes',
        reject='Recusar',
        accept='Aceitar',
        accepted='Sua escolha atual: aceitos.',
        rejected='Sua escolha atual: recusados.',
        label='Escolha de cookies',
        settings='Configurar cookies',
    ),
    'fr': dict(
        title='Cookies et statistiques du site — Zayvori',
        desc='Ce que zayvori.com compte, les cookies utilisés si vous les acceptez et comment changer d’avis.',
        h1='Cookies et statistiques du site',
        sub='Ce que ce site compte, et votre choix.',
        text='Acceptez-vous les cookies Google Analytics, pour voir d’où viennent les visites et les clics vers les stores&#8239;?',
        more='Détails',
        reject='Refuser',
        accept='Accepter',
        accepted='Votre choix actuel&#8239;: acceptés.',
        rejected='Votre choix actuel&#8239;: refusés.',
        label='Choix des cookies',
        settings='Gérer les cookies',
    ),
    'de': dict(
        title='Cookies und Website-Statistik — Zayvori',
        desc='Was zayvori.com zählt, welche Cookies es setzt, wenn du zustimmst, und wie du deine Wahl änderst.',
        h1='Cookies und Website-Statistik',
        sub='Was diese Website zählt, und deine Wahl.',
        text='Dürfen wir mit Cookies von Google Analytics sehen, woher Besuche und Store-Klicks kommen?',
        more='Details',
        reject='Ablehnen',
        accept='Akzeptieren',
        accepted='Deine aktuelle Wahl: akzeptiert.',
        rejected='Deine aktuelle Wahl: abgelehnt.',
        label='Cookie-Auswahl',
        settings='Cookie-Einstellungen',
    ),
    'it': dict(
        title='Cookie e statistiche del sito — Zayvori',
        desc='Cosa conta zayvori.com, quali cookie usa se li accetti e come cambiare la tua scelta.',
        h1='Cookie e statistiche del sito',
        sub='Cosa conta questo sito, e la tua scelta.',
        text='Possiamo usare i cookie di Google Analytics per vedere da dove arrivano visite e clic sugli store?',
        more='Dettagli',
        reject='Rifiuta',
        accept='Accetta',
        accepted='La tua scelta attuale: accettati.',
        rejected='La tua scelta attuale: rifiutati.',
        label='Scelta dei cookie',
        settings='Impostazioni cookie',
    ),
    'id': dict(
        title='Cookie dan statistik situs — Zayvori',
        desc='Apa yang dihitung zayvori.com, cookie apa yang dipakai jika Anda setuju, dan cara mengubah pilihan.',
        h1='Cookie dan statistik situs',
        sub='Apa yang dihitung situs ini, dan pilihan Anda.',
        text='Boleh kami memakai cookie Google Analytics untuk melihat asal kunjungan dan klik ke toko aplikasi?',
        more='Detail',
        reject='Tolak',
        accept='Terima',
        accepted='Pilihan Anda saat ini: diterima.',
        rejected='Pilihan Anda saat ini: ditolak.',
        label='Pilihan cookie',
        settings='Pengaturan cookie',
    ),
    'ja': dict(
        title='Cookie とサイトの統計 — Zayvori',
        desc='zayvori.com が集計する内容、同意した場合に使う Cookie、選択の変更方法について。',
        h1='Cookie とサイトの統計',
        sub='このサイトが集計する内容と、あなたの選択について。',
        text='訪問やストアへのクリックの経路を知るため、Google アナリティクスの Cookie を使ってもよいですか？',
        more='詳細',
        reject='拒否する',
        accept='同意する',
        accepted='現在の選択：同意',
        rejected='現在の選択：拒否',
        label='Cookie の選択',
        settings='Cookie の設定',
    ),
    'ko': dict(
        title='쿠키와 웹사이트 통계 — Zayvori',
        desc='zayvori.com이 집계하는 내용, 동의하면 사용하는 쿠키, 선택을 바꾸는 방법을 안내해요.',
        h1='쿠키와 웹사이트 통계',
        sub='이 웹사이트가 집계하는 내용과 내 선택이에요.',
        text='방문과 스토어 클릭이 어디에서 오는지 보기 위해 Google 애널리틱스 쿠키를 사용해도 될까요?',
        more='자세히',
        reject='거부',
        accept='동의',
        accepted='현재 선택: 동의',
        rejected='현재 선택: 거부',
        label='쿠키 선택',
        settings='쿠키 설정',
    ),
    'zh-hant': dict(
        title='Cookie 與網站統計 — Zayvori',
        desc='zayvori.com 統計哪些內容、你同意後會使用哪些 Cookie，以及如何更改選擇。',
        h1='Cookie 與網站統計',
        sub='這個網站統計哪些內容，以及你的選擇。',
        text='可以使用 Google Analytics 的 Cookie，了解造訪和商店點擊的來源嗎？',
        more='詳情',
        reject='拒絕',
        accept='同意',
        accepted='目前的選擇：同意',
        rejected='目前的選擇：拒絕',
        label='Cookie 選擇',
        settings='Cookie 設定',
    ),
}

GLOBE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
         'aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>')
CARET = ('<svg class="nav__lang-caret" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
         'stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>')

OTHERS = [l[0] for l in LANGS if l[0] != 'en']
REDIRECT = ('  <script>/* Visitors from outside the site whose browser prefers another of our languages go to it; ?lang=en stops this. Stores nothing (tools/make_pages.py). */'
            "(function(){try{var q=new URLSearchParams(location.search);if(q.get('lang')==='en')return;"
            "if(document.referrer&&new URL(document.referrer).host===location.host)return;"
            "var t=((navigator.languages&&navigator.languages[0])||navigator.language||'').toLowerCase(),l=t.split('-')[0];if(l==='in')l='id';"
            "if(l==='zh')l=/hant|-tw|-hk|-mo/.test(t)?'zh-hant':'';"
            f"if({OTHERS!r}.indexOf(l)<0)return;"
            # The next page's referrer would be this one, so the host that sent the visitor goes along (analytics.js reads and removes it).
            "var s=location.search;try{var r=new URL(document.referrer);if(/^https?:$/.test(r.protocol)&&!q.get('utm_source')){q.set('from',r.host);s='?'+q;}}catch(e){}"
            "location.replace('/'+l+(location.pathname==='/index.html'?'/':location.pathname)+s+location.hash);}catch(e){}})();</script>\n")

# The two store badges (hero and download card): home-src fragments hold <!--STORE-BADGES-->.
# The stores' own artwork, in each page's language, served from assets/badges. Both stores' rules:
# never redraw, recolor, animate or translate a badge; the App Store's (the black one) first; Google
# Play's at least as large; clear space of a quarter of the height. To update, download them again:
#   https://toolbox.marketingtools.apple.com/api/v2/badges/download-on-the-app-store/black/<en-us, es-mx…>
#   https://play.google.com/intl/en_us/badges/static/images/badges/<en, es-419…>_badge_web_generic.png
#   (only its transparent margin is trimmed, so the two line up)
# code: (App Store link label, Google Play link label, width of each badge at 52 px high)
BADGE = {
    'en': ('Download Zayvori on the App Store', 'Get Zayvori on Google Play', 156, 175),
    'es': ('Descarga Zayvori en el App Store', 'Descarga Zayvori en Google Play', 156, 175),
    'pt': ('Baixe o Zayvori na App Store', 'Baixe o Zayvori no Google Play', 156, 175),
    'fr': ('Télécharger Zayvori dans l’App Store', 'Télécharger Zayvori sur Google Play', 164, 175),
    'de': ('Zayvori im App Store laden', 'Zayvori bei Google Play holen', 156, 175),
    'it': ('Scarica Zayvori da App Store', 'Scarica Zayvori da Google Play', 156, 175),
    'id': ('Unduh Zayvori di App Store', 'Dapatkan Zayvori di Google Play', 156, 175),
    'ja': ('App Store で Zayvori を入手', 'Google Play で Zayvori を入手', 142, 175),
    'ko': ('App Store에서 Zayvori 받기', 'Google Play에서 Zayvori 받기', 169, 175),
    'zh-hant': ('在 App Store 下載 Zayvori', '在 Google Play 下載 Zayvori', 142, 175),
}


def badges(code):
    a_label, p_label, a_w, p_w = BADGE[code]
    return f'''<div class="stores">
  <a href="{APPSTORE}" class="store-badge" target="_blank" rel="noopener" aria-label="{a_label}"><img src="/assets/badges/app-store-{code}.svg" width="{a_w}" height="52" alt="" /></a>
  <a href="{PLAY}" class="store-badge" target="_blank" rel="noopener" aria-label="{p_label}"><img src="/assets/badges/google-play-{code}.png" width="{p_w}" height="52" alt="" /></a>
</div>'''


def with_badges(html, code):
    out = []
    for line in html.split('\n'):
        if line.strip() == '<!--STORE-BADGES-->':
            pad = line[:len(line) - len(line.lstrip())]
            out.append(indent(badges(code), len(pad)))
        else:
            out.append(line)
    return '\n'.join(out)


def url(kind, folder):
    page = FILES[kind].removesuffix('index.html')
    return f'/{folder}/{page}' if folder else f'/{page}'


def read(kind, code):
    return io.open(os.path.join(ROOT, f'{kind}-src', f'{code}.html'), encoding='utf-8').read().rstrip()


def indent(s, n):
    return '\n'.join((' ' * n + l) if l.strip() else l for l in s.split('\n'))


def consent(code):
    k = COOKIES[code]
    folder = next(f for (c, f, *_rest) in LANGS if c == code)
    return f'''  <section class="consent" aria-label="{k['label']}" tabindex="-1" data-nosnippet hidden>
    <p class="consent__text">{k['text']} <a href="{url('cookies', folder)}">{k['more']}</a> <strong data-consent-now="granted" hidden>{k['accepted']}</strong><strong data-consent-now="denied" hidden>{k['rejected']}</strong></p>
    <div class="consent__buttons">
      <button type="button" class="btn btn--sm" data-consent="denied">{k['reject']}</button>
      <button type="button" class="btn btn--sm" data-consent="granted">{k['accept']}</button>
    </div>
  </section>'''


def header(kind, code, folder, short):
    c = C[code]
    home = url('home', folder)
    current = ' aria-current="true"'  # kept out of the f-string: Python before 3.12 allows no backslash there
    menu = '\n'.join(
        f'          <li><a href="{url(kind, f)}" lang="{hl}" hreflang="{hr}"{current if k == code else ""}>{name}</a></li>'
        for (k, f, hl, hr, _, name, _) in LANGS)
    extra = (f'''        <a href="{home}#describe">{c['describe']}</a>
        <a href="{home}#premium">{c['premium']}</a>
''' if kind in WHOLE else '')
    current = ' aria-current="page"' if kind == 'help' else ''
    here = ' aria-current="page"' if kind == 'faq' else ''
    long = ' nav--long' if extra else ''  # see styles.css
    return f'''  <header class="nav{long}">
    <div class="nav__inner container">
      <a href="{home}" class="nav__logo" aria-label="{c['home']}">
        <img class="brandmark" src="/assets/favicon.svg" alt="" width="34" height="34" />
        <span class="nav__logo-text">Zayvori</span>
      </a>
      <nav class="nav__links" aria-label="Main">
        <a href="{home}#why">{c['why']}</a>
        <a href="{home}#templates">{c['templates']}</a>
{extra}        <a href="{url('help', folder)}"{current}>{c['help']}</a>
        <a href="{url('faq', folder)}"{here}>{c['faq']}</a>
        <a href="{PLAY}" class="btn btn--primary btn--sm" target="_blank" rel="noopener">{c['download']}</a>
      </nav>
      <details class="nav__lang">
        <summary aria-label="{c['language']}" title="{c['language']}">{GLOBE}<span>{short}</span>{CARET}</summary>
        <ul class="nav__lang-menu">
{menu}
        </ul>
      </details>
      <button class="nav__hamburger" aria-label="{c['menu']}" aria-expanded="false">
        <span></span><span></span><span></span>
      </button>
    </div>
  </header>'''


def footer(kind, code, folder):
    c = C[code]
    home = url('home', folder)
    current = ' aria-current="page"' if kind == 'help' else ''
    here = ' aria-current="page"' if kind == 'ai-goal-planner' else ''
    here_faq = ' aria-current="page"' if kind == 'faq' else ''
    return f'''  <footer class="footer">
    <div class="container">
      <div class="footer__inner">
        <a href="{home}" class="nav__logo" aria-label="{c['home']}">
          <img class="brandmark" src="/assets/favicon.svg" alt="" width="34" height="34" />
          <span class="nav__logo-text">Zayvori</span>
        </a>
        <nav class="footer__links" aria-label="Footer">
          <a href="{home}#why">{c['why']}</a>
          <a href="{home}#templates">{c['templates']}</a>
          <a href="{url('ai-goal-planner', folder)}"{here}>{c['planner']}</a>
          <a href="{url('help', folder)}"{current}>{c['help']}</a>
          <a href="{url('faq', folder)}"{here_faq}>{c['faq']}</a>
          <a href="/press.html">{c['press']}</a>
        </nav>
      </div>
      <div class="footer__bottom">
        <div class="footer__legal">
          <span>© 2026 Zayvori</span>
          <a href="/privacy.html">{c['privacy']}</a>
          <a href="/terms.html">{c['terms']}</a>
          <button type="button" data-cookie-settings hidden>{COOKIES[code]['settings']}</button>
          <a href="mailto:support@zayvori.com">support@zayvori.com</a>
        </div>
        <div class="footer__socials">
          <a href="https://x.com/zayvoriapp" class="footer__social" target="_blank" rel="noopener me" aria-label="Zayvori on X"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M18.9 2H22l-6.8 7.8L23 22h-6.2l-4.8-6.3L6.4 22H3.3l7.3-8.3L1 2h6.3l4.4 5.8zm-1.1 18h1.7L6.3 3.9H4.5z"/></svg></a>
          <a href="https://www.tiktok.com/@zayvori_app" class="footer__social" target="_blank" rel="noopener me" aria-label="Zayvori on TikTok"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M16.6 2h-3.4v13.4a2.9 2.9 0 1 1-2.9-2.9c.3 0 .6 0 .9.1V9.1a6.4 6.4 0 1 0 5.4 6.3V8.7a8 8 0 0 0 4.6 1.5V6.8a4.6 4.6 0 0 1-4.6-4.8z"/></svg></a>
          <a href="https://www.instagram.com/zayvoriapp/" class="footer__social" target="_blank" rel="noopener me" aria-label="Zayvori on Instagram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" focusable="false"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor" stroke="none"/></svg></a>
          <a href="https://www.pinterest.com/zayvoriapp/" class="footer__social" target="_blank" rel="noopener me" aria-label="Zayvori on Pinterest"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M12 2a10 10 0 0 0-3.6 19.3c-.1-.8-.2-2 0-2.9l1.2-5s-.3-.6-.3-1.5c0-1.4.8-2.5 1.8-2.5.9 0 1.3.7 1.3 1.4 0 .9-.6 2.2-.9 3.4-.2 1 .5 1.9 1.6 1.9 1.9 0 3.3-2 3.3-4.9 0-2.6-1.8-4.3-4.5-4.3-3 0-4.8 2.3-4.8 4.6 0 .9.4 1.9.8 2.4.1.1.1.2.1.3l-.3 1.2c0 .2-.2.3-.4.2-1.4-.6-2.2-2.6-2.2-4.2 0-3.4 2.5-6.6 7.2-6.6 3.8 0 6.7 2.7 6.7 6.3 0 3.8-2.4 6.8-5.7 6.8-1.1 0-2.2-.6-2.5-1.3l-.7 2.6c-.2 1-.9 2.2-1.4 2.9A10 10 0 1 0 12 2z"/></svg></a>
          <a href="https://www.youtube.com/@zayvoriapp" class="footer__social" target="_blank" rel="noopener me" aria-label="Zayvori on YouTube"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6-6.3 3.6z"/></svg></a>
        </div>
      </div>
    </div>
  </footer>

  <script src="/analytics.js" defer></script>
  <script src="/script.js" defer></script>
</body>
</html>
'''


def head(kind, code, folder, html_lang, og_locale):
    c = C[code]
    one = PAGES.get(kind, {}).get(code)
    title, desc = one if one else {'home': (c['home_title'], c['home_desc']), 'help': (c['help_title'], c['help_desc']),
                   'cookies': (COOKIES[code]['title'], COOKIES[code]['desc'])}[kind]
    alternates = '\n'.join(f'  <link rel="alternate" hreflang="{hr}" href="{SITE}{url(kind, f)}" />' for (_, f, _, hr, _, _, _) in LANGS)
    alternates += f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}{url(kind, "")}" />'
    og = ''
    others = '\n'.join(f'  <meta property="og:locale:alternate" content="{loc}" />' for (k, _, _, _, loc, _, _) in LANGS if k != code)
    if one:
        og = f'''
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Zayvori" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{SITE}{url(kind, folder)}" />
  <meta property="og:image" content="{SITE}/assets/og-image.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:locale" content="{og_locale}" />
{others}
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{SITE}/assets/og-image.png" />

  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "WebPage",
    "name": "{htmllib.unescape(title)}",
    "description": "{htmllib.unescape(desc)}",
    "inLanguage": "{html_lang}",
    "url": "{SITE}{url(kind, folder)}",
    "isPartOf": {{ "@type": "WebSite", "name": "Zayvori", "url": "{SITE}/" }}
  }}
  </script>'''
    if kind == 'home':
        og = f'''
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Zayvori" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{c['og_desc']}" />
  <meta property="og:url" content="{SITE}{url(kind, folder)}" />
  <meta property="og:image" content="{SITE}/assets/og-image.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:locale" content="{og_locale}" />
{others}
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{SITE}/assets/og-image.png" />

  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "Zayvori",
    "description": "{c['ld_desc']}",
    "inLanguage": "{html_lang}",
    "url": "{SITE}{url(kind, folder)}",
    "installUrl": "{PLAY}",
    "downloadUrl": "{PLAY}",
    "applicationCategory": "ProductivityApplication",
    "operatingSystem": "iOS, Android",
    "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
    "sameAs": ["{APPSTORE}", "{PLAY}", "https://x.com/zayvoriapp", "https://www.tiktok.com/@zayvori_app", "https://www.instagram.com/zayvoriapp/", "https://www.pinterest.com/zayvoriapp/", "https://www.youtube.com/@zayvoriapp"],
    "screenshot": "{SITE}/assets/og-image.png",
    "image": "{SITE}/assets/favicon.svg"
  }}
  </script>'''
    font = '\n  <link rel="preload" href="/assets/fonts/space-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin />' if kind == 'home' or one else ''
    redirect = REDIRECT if code == 'en' else ''
    # Site ownership checks: inert meta tags, no requests. Pinterest reads the home page.
    verify = '  <meta name="p:domain_verify" content="114b1fce8092e500bb66a118ced883cd" />\n' if (kind == 'home' and code == 'en') else ''
    return f'''<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
{redirect}  <title>{title}</title>
  <meta name="description" content="{desc}" />
{verify}  <link rel="canonical" href="{SITE}{url(kind, folder)}" />
{alternates}
  <meta name="theme-color" content="#6A4DFF" />{og}
  <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg" />
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />{font}
  <link rel="stylesheet" href="/styles.css" />
</head>
<body>
  <!-- Generated by tools/make_pages.py from {kind}-src/{code}.html: edit that, then rerun. -->
'''


def page(kind, code, folder, html_lang, og_locale, short):
    c = C[code]
    top = head(kind, code, folder, html_lang, og_locale) + '\n' + consent(code) + '\n\n' + header(kind, code, folder, short) + '\n\n'
    if kind in WHOLE:
        main = f'  <main>\n{indent(with_badges(read(kind, code), code), 4)}\n  </main>\n\n'
    else:
        eyebrow, h1, sub = ((c['help_eyebrow'], c['help_h1'], c['help_sub']) if kind == 'help'
                            else ('Zayvori', COOKIES[code]['h1'], COOKIES[code]['sub']))
        main = f'''  <main>
    <section class="legal-hero doodles">
      <div class="container">
        <span class="eyebrow">{eyebrow}</span>
        <h1>{h1}</h1>
        <p>{sub}</p>
      </div>
    </section>

    <section class="legal doodles">
      <div class="container">
        <div class="legal__body">
{indent(read(kind, code), 10)}
        </div>
      </div>
    </section>
  </main>

'''
    return top + main + footer(kind, code, folder)


def sitemap():
    def entry(loc, alts, updated):
        links = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{u}" />' for h, u in alts)
        return f'  <url>\n    <loc>{SITE}{loc}</loc><lastmod>{updated}</lastmod>{links}\n  </url>\n'
    out = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    for kind in FILES:
        alts = [(hr, url(kind, f)) for (_, f, _, hr, _, _, _) in LANGS] + [('x-default', url(kind, ''))]
        for (_, f, *_rest) in LANGS:
            out += entry(url(kind, f), alts, UPDATED[kind])
    out += f'  <url><loc>{SITE}/privacy.html</loc><lastmod>2027-01-01</lastmod></url>\n'
    out += f'  <url><loc>{SITE}/terms.html</loc><lastmod>2026-12-16</lastmod></url>\n'
    out += f'  <url><loc>{SITE}/press.html</loc><lastmod>2026-12-16</lastmod></url>\n</urlset>\n'
    io.open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(out)


def main():
    for kind, filename in FILES.items():
        anchors = None
        for code, folder, html_lang, _, og_locale, _, short in LANGS:
            if not os.path.exists(os.path.join(ROOT, f'{kind}-src', f'{code}.html')):
                print(f'skipped {kind} {code}: no {kind}-src/{code}.html yet')
                continue
            html = page(kind, code, folder, html_lang, og_locale, short)
            ids = sorted(set(re.findall(r'\sid="([a-z0-9-]+)"', html)))
            anchors = anchors if anchors is not None else ids
            if ids != anchors:
                sys.exit(f'{kind} {code}: section anchors differ from English: {sorted(set(ids) ^ set(anchors))}')
            out = os.path.join(ROOT, folder, filename) if folder else os.path.join(ROOT, filename)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            io.open(out, 'w', encoding='utf-8', newline='\n').write(html)
            print('wrote', os.path.relpath(out, ROOT))
    for name in HAND_MADE:
        path = os.path.join(ROOT, name)
        html = io.open(path, encoding='utf-8').read()
        new, n = re.subn(r'(<!-- CONSENT:[^>]*-->\n).*?(  <!-- /CONSENT -->)', lambda m: m[1] + consent('en') + '\n' + m[2], html, flags=re.S)
        if n != 1:
            sys.exit(f'{name}: no CONSENT comments for the cookie banner')
        io.open(path, 'w', encoding='utf-8', newline='\n').write(new)
        print('cookie banner in', name)
    sitemap()
    print('wrote sitemap.xml')


main()
