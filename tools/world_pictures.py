"""The words on the pictures in Suomi, Íslenska, Bahasa Indonesia, Türkçe, فارسی, Українська, Русский, 한국어, 日本語, 简体中文, हिन्दी, العربية, Ελληνικά, Tiếng Việt, ไทย and Čeština (make.py's WORDS, for PACK_LANG=fi, is, id, tr, fa,
uk, ru, ko, ja, zh, hi, ar, el, vi, th or cs). The places' names are the text's own (world/text/<lang>.txt), so the pictures and the text say the
same. Letters (SIL Open Font License, npm @fontsource): Rubik Black and Nunito (Cyrillic), Bagel Fat One and Nanum
Gothic (Korean), Mochiy Pop One and M PLUS Rounded 1c (Japanese), ZCOOL KuaiLe and Noto Sans SC (Chinese), Baloo 2 and Noto Sans Devanagari (Hindi), Lalezar and Cairo (Arabic and Persian), M PLUS Rounded 1c (Greek), Grandstander and Nunito (Vietnamese), Mitr (Thai); Luckiest Guy, Nunito and Fredoka
for Suomi, Íslenska, Bahasa Indonesia, Türkçe and Čeština as for Swedish. Each family's parts are merged by fonts() into $WORLD_FONTS (default /tmp/fk/full)."""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get('WORLD_FONTS', '/tmp/fk')       # the families' parts: ttf/<family>/*.ttf; merged: full/
CODES = ('fi', 'uk', 'ru', 'ko', 'ja', 'zh', 'hi', 'ar', 'is', 'id', 'tr', 'fa', 'el', 'vi', 'th', 'cs',
         'en-rot', 'en-arr', 'sw', 'nl', 'bn', 'ta', 'hu', 'ro', 'sk', 'hr', 'bg', 'et', 'sl')
SHAPED = ('hi', 'bn', 'ta', 'ar', 'fa')                                 # their letters join: drawn a word (hi), a line (ar) at once

# (display, plain, place names) and the letter whose height is a capital's, and how big it is beside one
STYLE = {
    'uk': ('rubik-900', 'nunito-800', 'rubik-800', 'Н', 1.0),
    'ru': ('rubik-900', 'nunito-800', 'rubik-800', 'Н', 1.0),
    'bg': ('rubik-900', 'nunito-800', 'rubik-800', 'Н', 1.0),
    'el': ('mplus-el-900', 'mplus-el-800', 'mplus-el-900', 'Η', 1.04),
    'ko': ('bagel', 'nanum-800', 'bagel', '마', 1.08),
    'ja': ('mochiy', 'mplus-800', 'mochiy', '日', 1.06),
    'zh': ('kuaile', 'noto-sc-700', 'kuaile', '日', 1.12),
    'hi': ('baloo2-800', 'noto-700', 'baloo2-700', 'क', 0.86),
    'bn': ('baloo-da-800', 'noto-bn-700', 'baloo-da-700', 'ক', 0.86),
    'ta': ('baloo-thambi-800', 'noto-ta-700', 'baloo-thambi-700', 'க', 0.86),
    'ar': ('lalezar', 'cairo-700', 'lalezar', 'ا', 0.98),
    'fa': ('lalezar', 'cairo-700', 'lalezar', 'ا', 0.98),
    'vi': ('grandstander-900', 'nunito-vi-800', 'grandstander-900', 'H', 1.0),
    'th': ('mitr-600', 'mitr-500', 'mitr-600', 'บ', 0.84),
}

OWN = {
    'fi': dict(
        menu=dict(start='ALOITA', copy='KOPIOI', erase='POISTA', score='PISTEET', new='UUSI', options='ASETUKSET', yes='KYLLÄ',
                  no='EI', quit='LOPETA', rumble='TÄRINÄ', sound='ÄÄNI', subtitles='TEKSTITYS', on='PÄÄLLÄ', off='POIS',
                  total='SUMMA'),
        press='PAINA', water='VESI', juice='MEHU', life='HENKI', time='AIKA', resume='JATKA', save='TALLENNA',
        exit='POISTU', yes='KYLLÄ', no='EI', end='LOPPU', holiday='Rentouttavaa lomaa!',
        guide1=['Tervetuloa Delfinosaarelle, etelän', 'merten helmeen! Täällä paistaa', 'aina aurinko, joten tule käymään!'],
        guide2=['Kauniita lahtia, vihreitä kukkuloita,', 'viehättäviä kyliä ja paljon muuta...', 'Suunnittele lomasi: Delfino Tours!'],
        click='KLIK!', total='SUMMA', score='PISTEET', episode='JAKSO', restart='ALOITA ALUSTA', players='Valitse pelaaja',
        press_start='PAINA START', starglow='TÄHTILOISTON TIE', waterpark='VESIPUISTO', lancia='LANCIA FREDDA -HUIPUT'),
    'uk': dict(
        menu=dict(start='ПОЧАТИ', copy='КОПІЯ', erase='СТЕРТИ', score='РАХУНОК', new='НОВА', options='НАЛАШТУВАННЯ', yes='ТАК',
                  no='НІ', quit='ВИЙТИ', rumble='ВІБРАЦІЯ', sound='ЗВУК', subtitles='СУБТИТРИ', on='УВІМК.', off='ВИМК.',
                  total='УСЬОГО'),
        press='ТИСНИ', water='ВОДА', juice='СІК', life='ЖИТТЯ', time='ЧАС', resume='ДАЛІ', save='ЗБЕРЕГТИ',
        exit='ВИЙТИ З РІВНЯ', yes='ТАК', no='НІ', end='КІНЕЦЬ', holiday='Гарної вам відпустки!',
        guide1=['Ласкаво просимо на острів Дельфіно,', 'сяйливу перлину південних морів! Тут', 'завжди сонячно, тож приїжджайте!'],
        guide2=['Мальовничі затоки, зелені пагорби, чарівні', 'села та багато іншого чекають на вас...', 'Плануйте відпустку з «Дельфіно Турс»!'],
        click='КЛАЦ!', total='УСЬОГО', score='РАХУНОК', episode='ЕПІЗОД', restart='СПОЧАТКУ', players='Обери гравця',
        press_start='ТИСНИ START', starglow='ЗОРЯНИЙ ШЛЯХ', waterpark='АКВАПАРК'),
    'ru': dict(
        menu=dict(start='НАЧАТЬ', copy='КОПИЯ', erase='СТЕРЕТЬ', score='СЧЁТ', new='НОВАЯ', options='НАСТРОЙКИ', yes='ДА',
                  no='НЕТ', quit='ВЫЙТИ', rumble='ВИБРАЦИЯ', sound='ЗВУК', subtitles='СУБТИТРЫ', on='ВКЛ.', off='ВЫКЛ.',
                  total='ВСЕГО'),
        press='НАЖМИ', water='ВОДА', juice='СОК', life='ЖИЗНЬ', time='ВРЕМЯ', resume='ПРОДОЛЖИТЬ', save='СОХРАНИТЬ',
        exit='ВЫЙТИ С УРОВНЯ', yes='ДА', no='НЕТ', end='КОНЕЦ', holiday='Приятного вам отпуска!',
        guide1=['Добро пожаловать на остров Дельфино,', 'сияющую жемчужину южных морей! Здесь', 'всегда солнечно, так что приезжайте!'],
        guide2=['Живописные бухты, зелёные холмы, уютные', 'деревни и многое другое ждут вас...', 'Планируйте отпуск с «Дельфино Турс»!'],
        click='ЩЁЛК!', total='ВСЕГО', score='СЧЁТ', episode='ЭПИЗОД', restart='ЗАНОВО', players='Выбери игрока',
        press_start='НАЖМИ START', starglow='ЗВЁЗДНЫЙ ПУТЬ', waterpark='АКВАПАРК'),
    'ko': dict(
        menu=dict(start='시작', copy='복사', erase='지우기', score='점수', new='새 파일', options='설정', yes='네', no='아니요',
                  quit='종료', rumble='진동', sound='소리', subtitles='자막', on='켬', off='끔', total='합계'),
        press='누르세요', water='물', juice='주스', life='체력', time='시간', resume='계속하기', save='저장하기',
        exit='스테이지 나가기', yes='네', no='아니요', end='끝', holiday='편안한 휴가 보내세요!',
        guide1=['남쪽 바다의 반짝이는 보석,', '델피노섬에 오신 것을 환영합니다!', '언제나 햇살 가득한 곳으로 놀러 오세요!'],
        guide2=['그림 같은 만, 완만한 언덕, 정겨운 마을...', '더 많은 즐거움이 여러분을 기다립니다.', '델피노 투어에서 휴가를 계획하세요!'],
        click='클릭!', total='합계', score='점수', episode='에피소드', restart='다시 시작', players='플레이어를 고르세요',
        press_start='START를 누르세요', starglow='별빛 길', waterpark='워터파크'),
    'ja': dict(
        menu=dict(start='スタート', copy='コピー', erase='けす', score='スコア', new='新規', options='オプション', yes='はい', no='いいえ',
                  quit='やめる', rumble='振動', sound='サウンド', subtitles='字幕', on='オン', off='オフ', total='合計'),
        press='おして', water='水', juice='ジュース', life='ライフ', time='タイム', resume='つづける', save='セーブする',
        exit='ステージを出る', yes='はい', no='いいえ', end='おわり', holiday='ゆったりバカンスを！',
        guide1=['南の海にかがやく宝石、', 'ドルピック島へようこそ！', 'いつも晴れの楽園へ、ぜひどうぞ！'],
        guide2=['美しい入江、なだらかな丘、かわいい村…', 'たくさんの楽しみがお待ちしています。', 'ご旅行の計画はドルピックツアーズへ！'],
        click='カチッ！', total='合計', score='スコア', episode='エピソード', restart='やり直す', players='プレイヤーを選んでね',
        press_start='STARTを押してね', starglow='星あかりの道', waterpark='ウォーターパーク'),
    'zh': dict(
        menu=dict(start='开始', copy='复制', erase='删除', score='分数', new='新游戏', options='选项', yes='是', no='否',
                  quit='退出', rumble='震动', sound='声音', subtitles='字幕', on='开', off='关', total='合计'),
        press='请按', water='水', juice='果汁', life='体力', time='时间', resume='继续', save='存档',
        exit='离开关卡', yes='是', no='否', end='剧终', holiday='祝您假期愉快！',
        guide1=['欢迎来到南海上闪耀的宝石——', '德尔菲诺岛！这里永远阳光灿烂，', '快来这座人间乐园吧！'],
        guide2=['美丽的海湾、翠绿的山丘、可爱的村庄……', '还有更多乐趣等着您。', '请到德尔菲诺旅行社规划您的假期！'],
        click='咔嚓！', total='合计', score='分数', episode='章节', restart='重新开始', players='请选择玩家',
        press_start='请按START', starglow='星光之路', waterpark='水上乐园'),
    'hi': dict(
        menu=dict(start='शुरू', copy='कॉपी', erase='मिटाएँ', score='स्कोर', new='नया', options='विकल्प', yes='हाँ', no='नहीं',
                  quit='बंद करें', rumble='कंपन', sound='आवाज़', subtitles='सबटाइटल', on='चालू', off='बंद', total='कुल'),
        press='दबाएँ', water='पानी', juice='रस', life='जान', time='समय', resume='जारी रखें', save='सेव करें',
        exit='लेवल से बाहर', yes='हाँ', no='नहीं', end='समाप्त', holiday='छुट्टियों का मज़ा लें!',
        guide1=['दक्षिणी सागर के चमकते रत्न,', 'डेल्फ़िनो द्वीप में आपका स्वागत है!', 'यहाँ हमेशा धूप रहती है, ज़रूर आइए!'],
        guide2=['सुंदर खाड़ियाँ, हरी पहाड़ियाँ, प्यारे गाँव', 'और बहुत कुछ आपका इंतज़ार कर रहा है...', 'डेल्फ़िनो टूर्स के साथ छुट्टी की योजना बनाएँ!'],
        click='क्लिक!', total='कुल', score='स्कोर', episode='एपिसोड', restart='फिर से शुरू', players='खिलाड़ी चुनें',
        press_start='START दबाएँ', starglow='सितारों की राह', waterpark='वॉटर पार्क'),
    'bn': dict(
        menu=dict(start='শুরু', copy='কপি', erase='মুছুন', score='স্কোর', new='নতুন', options='বিকল্প', yes='হ্যাঁ', no='না',
                  quit='বেরোন', rumble='কম্পন', sound='শব্দ', subtitles='সাবটাইটেল', on='চালু', off='বন্ধ', total='মোট'),
        press='চাপুন', water='জল', juice='রস', life='প্রাণ', time='সময়', resume='চালিয়ে যান', save='সেভ করুন',
        exit='পর্ব থেকে বেরোন', yes='হ্যাঁ', no='না', end='সমাপ্ত', holiday='আরামে ছুটি কাটান!',
        guide1=['দক্ষিণ সাগরের ঝলমলে রত্ন', 'ডেলফিনো দ্বীপে স্বাগতম! এখানে', 'সবসময় রোদ, ঘুরে যান একবার!'],
        guide2=['সুন্দর উপসাগর, সবুজ পাহাড়, মনোরম গ্রাম', 'আর আরও অনেক কিছু আপনার অপেক্ষায়...', 'ডেলফিনো ট্যুরসের সঙ্গে ছুটির পরিকল্পনা করুন!'],
        click='ক্লিক!', total='মোট', score='স্কোর', episode='পর্ব', restart='আবার শুরু', players='খেলোয়াড় বাছুন',
        press_start='START চাপুন', starglow='তারার পথ', waterpark='জলপার্ক'),
    'ta': dict(
        menu=dict(start='தொடங்கு', copy='நகல்', erase='அழி', score='மதிப்பெண்', new='புதிது', options='விருப்பங்கள்', yes='ஆம்', no='இல்லை',
                  quit='வெளியேறு', rumble='அதிர்வு', sound='ஒலி', subtitles='வசனங்கள்', on='இயக்கு', off='அணை', total='மொத்தம்'),
        press='அழுத்து', water='நீர்', juice='சாறு', life='உயிர்', time='நேரம்', resume='தொடரவும்', save='சேமி',
        exit='நிலையை விட்டு வெளியேறு', yes='ஆம்', no='இல்லை', end='முற்றும்', holiday='இனிய விடுமுறை அமையட்டும்!',
        guide1=['தென் கடலின் ஒளிரும் ரத்தினமான', 'டெல்ஃபினோ தீவுக்கு வருக! இங்கே', 'எப்போதும் வெயில், வந்து பாருங்கள்!'],
        guide2=['அழகிய விரிகுடாக்கள், பச்சை மலைகள்,', 'இனிய கிராமங்கள் உங்களுக்காக...', 'டெல்ஃபினோ டூர்ஸுடன் திட்டமிடுங்கள்!'],
        click='கிளிக்!', total='மொத்தம்', score='மதிப்பெண்', episode='அத்தியாயம்', restart='மீண்டும் தொடங்கு', players='வீரரைத் தேர்வுசெய்',
        press_start='START அழுத்து', starglow='நட்சத்திரப் பாதை', waterpark='நீர்ப்பூங்கா'),
    'ar': dict(
        menu=dict(start='ابدأ', copy='نسخ', erase='محو', score='النقاط', new='جديد', options='الإعدادات', yes='نعم', no='لا',
                  quit='خروج', rumble='الاهتزاز', sound='الصوت', subtitles='الترجمة', on='تشغيل', off='إيقاف', total='المجموع'),
        press='اضغط', water='ماء', juice='عصير', life='حياة', time='الوقت', resume='متابعة', save='حفظ',
        exit='الخروج من المرحلة', yes='نعم', no='لا', end='النهاية', holiday='نتمنى لك عطلة مريحة!',
        guide1=['أهلاً بكم في جزيرة دلفينو، جوهرة', 'البحار الجنوبية المتلألئة! الشمس', 'مشرقة هنا دائماً، فتعالوا لزيارتنا!'],
        guide2=['خلجان خلابة وتلال خضراء وقرى جميلة', 'والمزيد بانتظاركم... خططوا لعطلتكم', 'مع دلفينو تورز اليوم!'],
        click='انقر!', total='المجموع', score='النقاط', episode='الحلقة', restart='إعادة البدء', players='اختر اللاعب',
        press_start='اضغط START', starglow='طريق النجوم', waterpark='الحديقة المائية'),
    'is': dict(
        menu=dict(start='BYRJA', copy='AFRITA', erase='EYÐA', score='STIG', new='NÝTT', options='STILLINGAR', yes='JÁ',
                  no='NEI', quit='HÆTTA', rumble='TITRINGUR', sound='HLJÓÐ', subtitles='TEXTI', on='Á', off='AF',
                  total='ALLS'),
        press='ÝTTU', water='VATN', juice='SAFI', life='LÍF', time='TÍMI', resume='HALDA ÁFRAM', save='VISTA',
        exit='YFIRGEFA SVÆÐI', yes='JÁ', no='NEI', end='ENDIR', holiday='Hafið það gott í fríinu!',
        guide1=['Velkomin til Delfino-eyju, glitrandi', 'gimsteins suðurhafa! Hér skín sólin', 'alltaf, svo komdu í heimsókn!'],
        guide2=['Fagrar víkur, grænar hæðir, heillandi', 'þorp og margt fleira bíður þín...', 'Skipuleggðu fríið með Delfino Tours!'],
        click='SMELLT!', total='ALLS', score='STIG', episode='KAFLI', restart='BYRJA AFTUR', players='Veldu leikmann',
        press_start='ÝTTU Á START', starglow='STJÖRNULJÓSAVEGUR', waterpark='VATNAGARÐUR'),
    'id': dict(
        menu=dict(start='MULAI', copy='SALIN', erase='HAPUS', score='SKOR', new='BARU', options='OPSI', yes='YA',
                  no='TIDAK', quit='KELUAR', rumble='GETARAN', sound='SUARA', subtitles='SUBTITEL', on='NYALA', off='MATI',
                  total='TOTAL'),
        press='TEKAN', water='AIR', juice='JUS', life='NYAWA', time='WAKTU', resume='LANJUTKAN', save='SIMPAN',
        exit='KELUAR AREA', yes='YA', no='TIDAK', end='TAMAT', holiday='Selamat berlibur santai!',
        guide1=['Selamat datang di Pulau Delfino,', 'permata laut selatan! Di sini selalu', 'cerah, jadi datanglah berkunjung!'],
        guide2=['Teluk yang indah, bukit hijau, desa yang', 'menawan, dan banyak lagi menanti Anda...', 'Rencanakan liburan dengan Delfino Tours!'],
        click='KLIK!', total='TOTAL', score='SKOR', episode='EPISODE', restart='MULAI ULANG', players='Pilih Pemain',
        press_start='TEKAN START', starglow='JALAN CAHAYA BINTANG', waterpark='TAMAN AIR'),
    'tr': dict(
        menu=dict(start='BAŞLA', copy='KOPYALA', erase='SİL', score='PUAN', new='YENİ', options='AYARLAR', yes='EVET',
                  no='HAYIR', quit='ÇIK', rumble='TİTREŞİM', sound='SES', subtitles='ALTYAZI', on='AÇIK', off='KAPALI',
                  total='TOPLAM'),
        press='', water='SU', juice='MEYVE', life='CAN', time='SÜRE', resume='DEVAM ET', save='KAYDET',
        exit='BÖLÜMDEN ÇIK', yes='EVET', no='HAYIR', end='SON', holiday='Keyifli tatiller dileriz!',
        guide1=['Güney denizlerinin parlayan mücevheri', 'Delfino Adası\'na hoş geldiniz! Burada', 'güneş hep parlar, siz de gelin!'],
        guide2=['Göz alıcı koylar, yemyeşil tepeler, şirin', 'köyler ve daha fazlası sizi bekliyor...', 'Tatilinizi Delfino Tours ile planlayın!'],
        click='TIK!', total='TOPLAM', score='PUAN', episode='BÖLÜM', restart='YENİDEN BAŞLA', players='Oyuncu Seç',
        press_start='START\'A BAS', starglow='YILDIZ IŞIĞI YOLU', waterpark='SU PARKI'),
    'fa': dict(
        menu=dict(start='شروع', copy='کپی', erase='پاک کردن', score='امتیاز', new='جدید', options='تنظیمات', yes='بله', no='نه',
                  quit='خروج', rumble='لرزش', sound='صدا', subtitles='زیرنویس', on='روشن', off='خاموش', total='مجموع'),
        press='بزنید', water='آب', juice='آبمیوه', life='جان', time='زمان', resume='ادامه', save='ذخیره',
        exit='خروج از مرحله', yes='بله', no='نه', end='پایان', holiday='تعطیلات خوشی داشته باشید!',
        guide1=['به جزیره دلفینو، نگین درخشان', 'دریاهای جنوب، خوش آمدید! اینجا همیشه', 'آفتابی است، پس به دیدن ما بیایید!'],
        guide2=['خلیج‌های زیبا، تپه‌های سبز، دهکده‌های دلنشین', 'و خیلی چیزهای دیگر منتظر شماست...', 'تعطیلاتتان را با دلفینو تورز بچینید!'],
        click='کلیک!', total='مجموع', score='امتیاز', episode='قسمت', restart='شروع دوباره', players='انتخاب بازیکن',
        press_start='START را بزنید', starglow='راه نور ستاره', waterpark='پارک آبی'),
    'el': dict(
        menu=dict(start='ΕΝΑΡΞΗ', copy='ΑΝΤΙΓΡΑΦΗ', erase='ΔΙΑΓΡΑΦΗ', score='ΣΚΟΡ', new='ΝΕΟ', options='ΕΠΙΛΟΓΕΣ', yes='ΝΑΙ',
                  no='ΟΧΙ', quit='ΕΞΟΔΟΣ', rumble='ΔΟΝΗΣΗ', sound='ΗΧΟΣ', subtitles='ΥΠΟΤΙΤΛΟΙ', on='ΝΑΙ', off='ΟΧΙ',
                  total='ΣΥΝΟΛΟ'),
        press='ΠΑΤΑ', water='ΝΕΡΟ', juice='ΧΥΜΟΣ', life='ΖΩΗ', time='ΧΡΟΝΟΣ', resume='ΣΥΝΕΧΕΙΑ', save='ΑΠΟΘΗΚΕΥΣΗ',
        exit='ΕΞΟΔΟΣ ΠΙΣΤΑΣ', yes='ΝΑΙ', no='ΟΧΙ', end='ΤΕΛΟΣ', holiday='Καλές και ξεκούραστες διακοπές!',
        guide1=['Καλώς ήρθατε στο Νησί Ντελφίνο, το', 'πετράδι των νότιων θαλασσών! Εδώ έχει', 'πάντα ήλιο, ελάτε να μας δείτε!'],
        guide2=['Γραφικοί κόλποι, καταπράσινοι λόφοι, όμορφα', 'χωριά και άλλα πολλά σάς περιμένουν...', 'Κλείστε διακοπές με την Delfino Tours!'],
        click='ΚΛΙΚ!', total='ΣΥΝΟΛΟ', score='ΣΚΟΡ', episode='ΕΠΕΙΣΟΔΙΟ', restart='ΑΠΟ ΤΗΝ ΑΡΧΗ', players='Διάλεξε παίκτη',
        press_start='ΠΑΤΑ START', starglow='ΑΣΤΕΡΟΔΡΟΜΟΣ', waterpark='ΥΔΑΤΙΝΟ ΠΑΡΚΟ'),
    'vi': dict(
        menu=dict(start='BẮT ĐẦU', copy='CHÉP', erase='XÓA', score='ĐIỂM', new='MỚI', options='CÀI ĐẶT', yes='CÓ',
                  no='KHÔNG', quit='THOÁT', rumble='RUNG', sound='ÂM THANH', subtitles='PHỤ ĐỀ', on='BẬT', off='TẮT',
                  total='TỔNG'),
        press='NHẤN', water='NƯỚC', juice='NƯỚC ÉP', life='MẠNG', time='GIỜ', resume='TIẾP TỤC', save='LƯU',
        exit='RỜI KHU VỰC', yes='CÓ', no='KHÔNG', end='HẾT', holiday='Chúc kỳ nghỉ thư giãn!', plaza='QUẢNG TRƯỜNG DELFINO',
        guide1=['Chào mừng đến Đảo Delfino, viên ngọc', 'lấp lánh của biển phương nam! Ở đây', 'luôn đầy nắng, hãy ghé thăm nhé!'],
        guide2=['Vịnh đẹp như tranh, đồi xanh thoai thoải,', 'làng quê duyên dáng và nhiều điều nữa...', 'Lên kế hoạch cùng Delfino Tours!'],
        click='TÁCH!', total='TỔNG', score='ĐIỂM', episode='TẬP', restart='CHƠI LẠI', players='Chọn người chơi',
        press_start='NHẤN START', starglow='ĐƯỜNG ÁNH SAO', waterpark='CÔNG VIÊN NƯỚC', lily='THÀNH PHỐ RED LILY'),
    'th': dict(
        menu=dict(start='เริ่ม', copy='คัดลอก', erase='ลบ', score='คะแนน', new='ใหม่', options='ตั้งค่า', yes='ใช่', no='ไม่',
                  quit='ออก', rumble='การสั่น', sound='เสียง', subtitles='คำบรรยาย', on='เปิด', off='ปิด', total='รวม'),
        press='กด', water='น้ำ', juice='น้ำผลไม้', life='ชีวิต', time='เวลา', resume='เล่นต่อ', save='บันทึก',
        exit='ออกจากด่าน', yes='ใช่', no='ไม่', end='จบ', holiday='ขอให้เป็นวันหยุดแสนสบาย!',
        guide1=['ยินดีต้อนรับสู่เกาะเดลฟิโน อัญมณี', 'ส่องประกายแห่งทะเลใต้! ที่นี่แดดออก', 'เสมอ แวะมาเที่ยวกันนะ!'],
        guide2=['อ่าวงดงาม เนินเขาเขียวขจี หมู่บ้านน่ารัก', 'และอีกมากมายรอคุณอยู่...', 'วางแผนเที่ยวกับเดลฟิโนทัวร์!'],
        click='คลิก!', total='รวม', score='คะแนน', episode='ตอน', restart='เริ่มใหม่', players='เลือกผู้เล่น',
        press_start='กด START', starglow='เส้นทางแสงดาว', waterpark='สวนน้ำ'),
    'cs': dict(
        menu=dict(start='START', copy='KOPIE', erase='SMAZAT', score='SKÓRE', new='NOVÁ', options='NASTAVENÍ', yes='ANO',
                  no='NE', quit='KONEC', rumble='VIBRACE', sound='ZVUK', subtitles='TITULKY', on='ZAP.', off='VYP.',
                  total='CELKEM'),
        press='STISK', water='VODA', juice='DŽUS', life='ŽIVOT', time='ČAS', resume='POKRAČOVAT', save='ULOŽIT',
        exit='OPUSTIT OBLAST', yes='ANO', no='NE', end='KONEC', holiday='Přejeme klidnou dovolenou!',
        guide1=['Vítejte na Ostrově Delfino, třpytivém', 'klenotu jižních moří! Tady vždy svítí', 'slunce, tak nás přijeďte navštívit!'],
        guide2=['Malebné zátoky, zelené kopce, půvabné', 'vesničky a mnohem víc na vás čeká...', 'Naplánujte dovolenou s Delfino Tours!'],
        click='CVAK!', total='CELKEM', score='SKÓRE', episode='EPIZODA', restart='ZNOVU', players='Vyber hráče',
        press_start='STISKNI START', starglow='HVĚZDNÁ CESTA', waterpark='VODNÍ PARK'),
    'en-rot': dict(
        menu=dict(start='LET\'S GO', copy='CTRL C', erase='YEET', score='AURA', new='FRESH', options='VIBES', yes='BET',
                  no='NAH', quit='DIP', rumble='BRRR', sound='BEATS', subtitles='YAP TEXT', on='LIT', off='MID',
                  total='TOTAL'),
        press='SMASH', water='DRIP', juice='SAUCE', life='AURA', time='TIME', resume='KEEP GRINDING', save='SAVE FR',
        exit='DIP OUT', yes='BET', no='NAH', end='GG', holiday='Have a goated vacation, chat!',
        guide1=['Welcome to Isle Delfino, the most goated', 'island in the southern seas! The sun is', 'always out, no cap, so pull up!'],
        guide2=['Aura-filled bays, sigma hills, bussin', 'seafood and way more are waiting, chat...', 'Hit up Delfino Tours. Maximum rizz!'],
        click='CLICK!', total='TOTAL', score='AURA', episode='ARC', restart='RUN IT BACK', players='Pick Your Main',
        press_start='SMASH START', starglow='AURA ROAD', waterpark='DRIP PARK'),
    'en-arr': dict(
        menu=dict(start='SET SAIL', copy='COPY', erase='SCUTTLE', score='BOOTY', new='NEW', options='RIGGIN\'', yes='AYE',
                  no='NAY', quit='ABANDON', rumble='RUMBLE', sound='SHANTIES', subtitles='SUBTITLES', on='AYE', off='NAY',
                  total='TOTAL'),
        press='PRESS', water='BRINE', juice='GROG', life='LIFE', time='TIME', resume='SAIL ON', save='LOG IT',
        exit='ABANDON SHIP', yes='AYE', no='NAY', end='THE END', holiday='Have a fine shore leave, matey!',
        guide1=['Ahoy! Welcome to Isle Delfino, sparklin\'', 'jewel o\' the southern seas! The sun be', 'always shinin\', so drop anchor here!'],
        guide2=['Fine coves, rollin\' hills, charmin\' ports', 'an\' more be waitin\' fer ye, matey...', 'Chart yer course with Delfino Tours!'],
        click='CLICK!', total='TOTAL', score='BOOTY', episode='VOYAGE', restart='SAIL AGAIN', players='Pick Yer Captain',
        press_start='PRESS START', starglow='STARGLOW ROAD', waterpark='WATER PARK'),
    'sw': dict(
        menu=dict(start='ANZA', copy='NAKILI', erase='FUTA', score='ALAMA', new='MPYA', options='MIPANGILIO', yes='NDIYO',
                  no='HAPANA', quit='ONDOKA', rumble='MTETEMO', sound='SAUTI', subtitles='MANUKUU', on='WASHA', off='ZIMA',
                  total='JUMLA'),
        press='GUSA', water='MAJI', juice='JUISI', life='UHAI', time='MUDA', resume='ENDELEA', save='HIFADHI',
        exit='TOKA ENEO', yes='NDIYO', no='HAPANA', end='MWISHO', holiday='Likizo njema ya kupumzika!',
        guide1=['Karibu Kisiwa cha Delfino, kito', 'kinachong\'aa cha bahari ya kusini! Hapa', 'jua huwaka daima, njoo utembelee!'],
        guide2=['Ghuba nzuri, vilima vya kijani, vijiji vya', 'kupendeza na mengi zaidi yanakungoja...', 'Panga likizo yako na Delfino Tours!'],
        click='BOFYA!', total='JUMLA', score='ALAMA', episode='KIPINDI', restart='ANZA UPYA', players='Chagua Mchezaji',
        press_start='GUSA START', starglow='NJIA YA NYOTA', waterpark='BUSTANI YA MAJI'),
    'nl': dict(
        menu=dict(start='START', copy='KOPIE', erase='WIS', score='SCORE', new='NIEUW', options='OPTIES', yes='JA',
                  no='NEE', quit='STOP', rumble='TRILLEN', sound='GELUID', subtitles='ONDERTITELS', on='AAN', off='UIT',
                  total='TOTAAL'),
        press='DRUK', water='WATER', juice='SAP', life='LEVEN', time='TIJD', resume='VERDER', save='OPSLAAN',
        exit='VERLAAT GEBIED', yes='JA', no='NEE', end='EINDE', holiday='Een ontspannen vakantie!',
        guide1=['Welkom op Isla Delfino, het fonkelende', 'juweel van de zuidelijke zeeën! De zon', 'schijnt hier altijd, dus kom langs!'],
        guide2=['Schilderachtige baaien, groene heuvels,', 'charmante dorpjes en nog veel meer...', 'Plan je vakantie met Delfino Tours!'],
        click='KLIK!', total='TOTAAL', score='SCORE', episode='EPISODE', restart='OPNIEUW', players='Kies een speler',
        press_start='DRUK OP START', starglow='STERRENLICHTWEG', waterpark='WATERPARK'),
    'hu': dict(
        menu=dict(start='INDÍTÁS', copy='MÁSOLÁS', erase='TÖRLÉS', score='PONTOK', new='ÚJ', options='BEÁLLÍTÁSOK', yes='IGEN',
                  no='NEM', quit='KILÉPÉS', rumble='REZGÉS', sound='HANG', subtitles='FELIRATOK', on='BE', off='KI',
                  total='ÖSSZES'),
        press='NYOMD', water='VÍZ', juice='LÉ', life='ÉLET', time='IDŐ', resume='FOLYTATÁS', save='MENTÉS',
        exit='PÁLYA ELHAGYÁSA', yes='IGEN', no='NEM', end='VÉGE', holiday='Pihentető nyaralást!',
        guide1=['Üdvözöl a Delfino-sziget, a déli', 'tengerek ragyogó ékköve! Itt mindig', 'süt a nap, látogass el hozzánk!'],
        guide2=['Festői öblök, zöldellő dombok, bájos', 'falvak és még sok más vár rád...', 'Tervezz a Delfino Tours segítségével!'],
        click='KLIKK!', total='ÖSSZES', score='PONTOK', episode='EPIZÓD', restart='ÚJRAKEZDÉS', players='Válassz játékost',
        press_start='NYOMD MEG: START', starglow='CSILLAGFÉNY ÚT', waterpark='VÍZIPARK'),
    'ro': dict(
        menu=dict(start='ÎNCEPE', copy='COPIAZĂ', erase='ȘTERGE', score='SCOR', new='NOU', options='OPȚIUNI', yes='DA',
                  no='NU', quit='IEȘIRE', rumble='VIBRAȚII', sound='SUNET', subtitles='SUBTITRĂRI', on='DA', off='NU',
                  total='TOTAL'),
        press='APASĂ', water='APĂ', juice='SUC', life='VIAȚĂ', time='TIMP', resume='CONTINUĂ', save='SALVEAZĂ',
        exit='IEȘI DIN ZONĂ', yes='DA', no='NU', end='SFÂRȘIT', holiday='Vacanță relaxantă!',
        guide1=['Bine ați venit pe Insula Delfino, perla', 'strălucitoare a mărilor sudului! Aici', 'e mereu soare, așa că vizitați-ne!'],
        guide2=['Golfuri pitorești, dealuri verzi, sate', 'fermecătoare și multe altele vă așteaptă...', 'Planificați vacanța cu Delfino Tours!'],
        click='CLIC!', total='TOTAL', score='SCOR', episode='EPISOD', restart='REÎNCEPE', players='Alege jucătorul',
        press_start='APASĂ START', starglow='DRUMUL STELELOR', waterpark='PARC ACVATIC'),
    'sk': dict(
        menu=dict(start='ŠTART', copy='KÓPIA', erase='ZMAZAŤ', score='SKÓRE', new='NOVÁ', options='NASTAVENIA', yes='ÁNO',
                  no='NIE', quit='KONIEC', rumble='VIBRÁCIE', sound='ZVUK', subtitles='TITULKY', on='ZAP.', off='VYP.',
                  total='SPOLU'),
        press='STLAČ', water='VODA', juice='DŽÚS', life='ŽIVOT', time='ČAS', resume='POKRAČOVAŤ', save='ULOŽIŤ',
        exit='OPUSTIŤ OBLASŤ', yes='ÁNO', no='NIE', end='KONIEC', holiday='Prajeme pokojnú dovolenku!',
        guide1=['Vitajte na Ostrove Delfino, trblietavom', 'klenote južných morí! Tu vždy svieti', 'slnko, tak nás príďte navštíviť!'],
        guide2=['Malebné zátoky, zelené kopce, pôvabné', 'dedinky a oveľa viac na vás čaká...', 'Naplánujte dovolenku s Delfino Tours!'],
        click='CVAK!', total='SPOLU', score='SKÓRE', episode='EPIZÓDA', restart='ODZNOVA', players='Vyber hráča',
        press_start='STLAČ START', starglow='HVIEZDNA CESTA', waterpark='VODNÝ PARK'),
    'hr': dict(
        menu=dict(start='POČNI', copy='KOPIRAJ', erase='OBRIŠI', score='BODOVI', new='NOVO', options='POSTAVKE', yes='DA',
                  no='NE', quit='IZAĐI', rumble='VIBRACIJA', sound='ZVUK', subtitles='TITLOVI', on='UKLJ.', off='ISKLJ.',
                  total='UKUPNO'),
        press='TIPKA', water='VODA', juice='SOK', life='ŽIVOT', time='VRIJEME', resume='NASTAVI', save='SPREMI',
        exit='NAPUSTI PODRUČJE', yes='DA', no='NE', end='KRAJ', holiday='Ugodan i opuštajući odmor!',
        guide1=['Dobro došli na Otok Delfino, blistavi', 'dragulj južnih mora! Ovdje sunce', 'uvijek sja, zato nas posjetite!'],
        guide2=['Slikovite uvale, zeleni brežuljci, ljupka', 'sela i još mnogo toga čeka vas...', 'Isplanirajte odmor s Delfino Toursom!'],
        click='KLIK!', total='UKUPNO', score='BODOVI', episode='EPIZODA', restart='ISPOČETKA', players='Odaberi igrača',
        press_start='PRITISNI START', starglow='ZVJEZDANI PUT', waterpark='VODENI PARK'),
    'bg': dict(
        menu=dict(start='НАЧАЛО', copy='КОПИЕ', erase='ИЗТРИЙ', score='ТОЧКИ', new='НОВ', options='НАСТРОЙКИ', yes='ДА',
                  no='НЕ', quit='ИЗХОД', rumble='ВИБРАЦИЯ', sound='ЗВУК', subtitles='СУБТИТРИ', on='ВКЛ.', off='ИЗКЛ.',
                  total='ОБЩО'),
        press='НАТИС', water='ВОДА', juice='СОК', life='ЖИВОТ', time='ВРЕМЕ', resume='ПРОДЪЛЖИ', save='ЗАПАЗИ',
        exit='НАПУСНИ НИВОТО', yes='ДА', no='НЕ', end='КРАЙ', holiday='Приятна и спокойна почивка!',
        guide1=['Добре дошли на остров Делфино,', 'блестящото бижу на южните морета! Тук', 'винаги е слънчево, елате на гости!'],
        guide2=['Живописни заливи, зелени хълмове,', 'чаровни селца и още много ви очакват...', 'Планирайте почивка с «Делфино Турс»!'],
        click='ЩРАК!', total='ОБЩО', score='ТОЧКИ', episode='ЕПИЗОД', restart='ОТНАЧАЛО', players='Избери играч',
        press_start='НАТИСНИ START', starglow='ЗВЕЗДЕН ПЪТ', waterpark='ВОДЕН ПАРК'),
    'et': dict(
        menu=dict(start='ALUSTA', copy='KOPEERI', erase='KUSTUTA', score='PUNKTID', new='UUS', options='SEADED', yes='JAH',
                  no='EI', quit='VÄLJU', rumble='VIBRA', sound='HELI', subtitles='SUBTIITRID', on='SEES', off='VÄLJAS',
                  total='KOKKU'),
        press='NUPP', water='VESI', juice='MAHL', life='ELU', time='AEG', resume='JÄTKA', save='SALVESTA',
        exit='LAHKU ALALT', yes='JAH', no='EI', end='LÕPP', holiday='Mõnusat puhkust!',
        guide1=['Tere tulemast Delfino saarele, lõuna-', 'merede säravasse pärlisse! Siin paistab', 'alati päike, seega tule külla!'],
        guide2=['Maalilised lahed, rohelised künkad,', 'võluvad külad ja palju muud ootab sind...', 'Plaani puhkus koos Delfino Toursiga!'],
        click='KLÕPS!', total='KOKKU', score='PUNKTID', episode='EPISOOD', restart='UUESTI', players='Vali mängija',
        press_start='VAJUTA START', starglow='TÄHEVALGUSE TEE', waterpark='VEEPARK'),
    'sl': dict(
        menu=dict(start='ZAČNI', copy='KOPIRAJ', erase='IZBRIŠI', score='TOČKE', new='NOVO', options='NASTAVITVE', yes='DA',
                  no='NE', quit='IZHOD', rumble='VIBRIRANJE', sound='ZVOK', subtitles='PODNAPISI', on='VKLOP', off='IZKLOP',
                  total='SKUPAJ'),
        press='TIPKA', water='VODA', juice='SOK', life='ŽIVLJENJE', time='ČAS', resume='NADALJUJ', save='SHRANI',
        exit='ZAPUSTI OBMOČJE', yes='DA', no='NE', end='KONEC', holiday='Želimo vam sproščen dopust!',
        guide1=['Dobrodošli na Otoku Delfino, bleščečem', 'dragulju južnih morij! Tukaj sonce', 'vedno sije, zato nas obiščite!'],
        guide2=['Slikoviti zalivi, zeleni griči, očarljive', 'vasice in še mnogo več vas čaka...', 'Načrtujte dopust z Delfino Tours!'],
        click='KLIK!', total='SKUPAJ', score='TOČKE', episode='EPIZODA', restart='ZNOVA', players='Izberi igralca',
        press_start='PRITISNI START', starglow='ZVEZDNA POT', waterpark='VODNI PARK'),
}
# the lines of world/text with the places' names: capitals 156-165, plain 302-311, Super Mario Eclipse's 1738-1752
PLACE = ['airport', 'dolpictown', 'bianco', 'ricco', 'mamma', 'pinna', 'sirena', 'monte', 'mare', 'corona']
ECL = dict(erto=1738, lighthouse=1739, warship=1740, lacrima=1741, monte_pit=1742, mario_d=1744, lancia=1745, yoshi_v=1747,
           lily=1749, peach_b=1750, spettro=1751)


def words(code):
    w = dict(OWN[code])
    text = {}
    for line in open(os.path.join(HERE, 'world', 'text', code + '.txt'), encoding='utf-8'):
        n, _, t = line.rstrip('\n').partition('|')
        if n.isdigit():
            text[int(n)] = t
    caps = {k: text[156 + i] for i, k in enumerate(PLACE)}
    w['airport'] = caps.pop('airport')
    if 'plaza' in w:                                    # (its name in the text is shorter, to fit)
        caps['dolpictown'] = w.pop('plaza')
    w['stages'] = caps
    w['places'] = [text[302 + i] for i in range(10)]
    if ' ' in w['places'][9]:
        w['places'][9] = '\n'.join(w['places'][9].split(' ', 1))      # (two lines, as the English one)
    w['places'][9] = w['places'][9].replace('コロナマウンテン', 'コロナ\nマウンテン').replace('Corona-fjall', 'Corona-\nfjall').replace('ภูเขาโคโรนา', 'ภูเขา\nโคโรนา')
    w['ecl'] = {k: text[n] for k, n in ECL.items()}
    for k in ('starglow', 'waterpark', 'lancia', 'lily'):
        if k in w:
            w['ecl'][k] = w.pop(k)
    return w


def fonts(only=None):
    """Each family's parts merged into one font: full/<name>.ttf (only: these names)."""
    from fontTools.merge import Merger
    from fontTools.ttLib import TTFont
    from fontTools import subset
    os.makedirs(os.path.join(FONTS, 'full'), exist_ok=True)
    part = lambda *p: [os.path.join(FONTS, 'ttf', x) for x in p]
    # Korean and Japanese come in 120 slices: the ones with the letters used
    used = {c for v in OWN['ko'].values() for c in repr(v)} | set(open(os.path.join(HERE, 'world', 'text', 'ko.txt'), encoding='utf-8').read()[:0])
    used |= {c for v in words('ko').values() for c in repr(v)}
    used |= {c for v in words('zh').values() for c in repr(v)}
    used |= {c for v in words('ja').values() for c in repr(v)}
    def slices(fam, pat='*'):
        out = []
        for f in sorted(glob.glob(os.path.join(FONTS, 'ttf', fam, pat + '.ttf'))):
            if any(ord(c) in TTFont(f).getBestCmap() for c in used if ord(c) > 0x20):
                out.append(f)
        return out
    for name, files in {
        'rubik-900': part('rubik/rubik-cyrillic-900-normal.ttf', 'rubik/rubik-latin-900-normal.ttf'),
        'rubik-800': part('rubik/rubik-cyrillic-800-normal.ttf', 'rubik/rubik-latin-800-normal.ttf'),
        'nunito-800': part('nunito/nunito-cyrillic-800-normal.ttf', 'nunito/nunito-latin-800-normal.ttf'),
        'mplus-el-900': part('mplus/m-plus-rounded-1c-latin-900-normal.ttf', 'mplus/m-plus-rounded-1c-greek-900-normal.ttf'),
        'mplus-el-800': part('mplus/m-plus-rounded-1c-latin-800-normal.ttf', 'mplus/m-plus-rounded-1c-greek-800-normal.ttf'),
        'bagel': slices('bagel-fat-one'), 'nanum-800': slices('nanum-gothic'),
        'mochiy': slices('mochiy-pop-one'), 'mplus-800': [os.path.join(HERE, 'world', 'fonts', 'japanese-mplus-rounded-1c.ttf')],
        'kuaile': slices('zcool-kuaile'), 'noto-sc-700': [os.path.join(HERE, 'world', 'fonts', 'chinese-noto-sans-sc.ttf')],
        'baloo2-800': part('baloo-2/baloo-2-devanagari-800-normal.ttf', 'baloo-2/baloo-2-latin-800-normal.ttf'),
        'baloo2-700': part('baloo-2/baloo-2-devanagari-700-normal.ttf', 'baloo-2/baloo-2-latin-700-normal.ttf'),
        'noto-700': part('noto-sans-devanagari/noto-sans-devanagari-devanagari-700-normal.ttf', 'noto-sans-devanagari/noto-sans-devanagari-latin-700-normal.ttf'),
        'baloo-da-800': part('baloo-da-2/baloo-da-2-bengali-800-normal.ttf', 'baloo-da-2/baloo-da-2-latin-800-normal.ttf'),
        'baloo-da-700': part('baloo-da-2/baloo-da-2-bengali-700-normal.ttf', 'baloo-da-2/baloo-da-2-latin-700-normal.ttf'),
        'noto-bn-700': part('noto-sans-bengali/noto-sans-bengali-bengali-700-normal.ttf', 'noto-sans-bengali/noto-sans-bengali-latin-700-normal.ttf'),
        'baloo-thambi-800': part('baloo-thambi-2/baloo-thambi-2-tamil-800-normal.ttf', 'baloo-thambi-2/baloo-thambi-2-latin-800-normal.ttf'),
        'baloo-thambi-700': part('baloo-thambi-2/baloo-thambi-2-tamil-700-normal.ttf', 'baloo-thambi-2/baloo-thambi-2-latin-700-normal.ttf'),
        'noto-ta-700': part('noto-sans-tamil/noto-sans-tamil-tamil-700-normal.ttf', 'noto-sans-tamil/noto-sans-tamil-latin-700-normal.ttf'),
        'lalezar': part('lalezar/lalezar-arabic-400-normal.ttf', 'lalezar/lalezar-latin-400-normal.ttf'),
        'grandstander-900': part(*('grandstander/grandstander-%s-900-normal.ttf' % x for x in ('latin', 'latin-ext', 'vietnamese'))),
        'nunito-vi-800': part(*('nunito/nunito-%s-800-normal.ttf' % x for x in ('latin', 'latin-ext', 'vietnamese'))),
        'mitr-600': part('mitr/mitr-thai-600-normal.ttf', 'mitr/mitr-latin-600-normal.ttf'),
        'mitr-500': part('mitr/mitr-thai-500-normal.ttf', 'mitr/mitr-latin-500-normal.ttf'),
        'cairo-700': part('cairo/cairo-arabic-700-normal.ttf', 'cairo/cairo-latin-700-normal.ttf'),
    }.items():
        if only and name not in only:
            continue
        m = Merger().merge(files) if len(files) > 1 else TTFont(files[0])
        m.save(os.path.join(FONTS, 'full', name + '.ttf'))
        print(name, len(files), 'parts,', len(m.getBestCmap()), 'letters')


def path(name):
    return os.path.join(FONTS, 'full', name + '.ttf')


def missing(code):
    """Letters of the words that its fonts lack."""
    from fontTools.ttLib import TTFont
    text = re.sub(r"\\n|[{}\[\]'\",:]", '', ' '.join(repr(v) for v in words(code).values()))
    return {n: ''.join(sorted({c for c in text if ord(c) > 0x7f and ord(c) not in TTFont(path(n)).getBestCmap()})) for n in STYLE[code][:3]}


if __name__ == '__main__':
    fonts()
    for c in STYLE:
        print(c, missing(c))
