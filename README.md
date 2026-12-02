# Sudoku 2

Sudokuyu hep çok sevmişimdir, bu yüzden sudoku 2'yi kendim yapmak istedim. Bu projeyi Tkinter ile yaptım. Her oyunda yeni bir bulmaca üretiyor. Dış bağımlılığı yok, Python'la birlikte gelen kütüphaneler yetiyor.

## Kurulum

Python 3.12 ya da daha yeni bir sürüm gerekiyor.

```bash
git clone https://github.com/omersariiyar/sudoku-2.git
cd sudoku-2
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -e .
```

Linux'ta Tkinter ayrı bir paket olarak gelebilir. Pencere açılmazsa önce onu kur (Ubuntu'da `sudo apt install python3-tk`).

## Oynamak

```bash
sudoku
```

Üstteki **Kolay**, **Orta** ve **Zor** butonları o zorlukta yeni bir oyun başlatır. Kolay bulmacada 40, ortada 32, zorda 26 rakam hazır verilir.

Takıldığında **İpucu** butonu rastgele bir boş hücreye doğru rakamı yazar. İpucu can götürmez. **Çöz** butonu ise bulmacanın geri kalanını hücre hücre doldurarak sona kadar çözer. Yanlış yazdığın rakamlar varsa onları da düzeltir.

| Tuş | Ne yapar |
|---|---|
| Fareyle tıklama ya da ok tuşları | Hücre seçer |
| 1-9 | Seçili hücreye rakam yazar |
| Backspace, Delete ya da 0 | Seçili hücreyi siler |

Hazır verilen rakamlar siyah ve kalın, senin yazdıkların mavi görünür. Aynı satırda, sütunda ya da 3x3 kutuda tekrar eden rakamlar kırmızıya döner. Seçili hücrenin satırı, sütunu ve kutusu açık renkle, tahtadaki aynı rakamlar biraz daha koyu renkle işaretlenir. Sağ üstteki sayaç bulmacayı ne kadar sürede çözdüğünü gösterir.

Her oyuna üç canla başlarsın. Aynı satırda, sütunda ya da kutuda zaten bulunan bir rakamı yazdığında bir canın gider. Üç canın da bitince süpriz bir yılan çıkar ve seni kovalamaya başlar. Ok tuşlarıyla yönünü değiştirerek yılandan kaçarsın. Yılan her adımda biraz daha hızlanır ve zamanla uzar. Seni yakaladığında kaç saniye dayandığın gösterilir, ardından aynı zorlukta yeni bir bulmaca başlar.

## Bulmacalar nasıl üretiliyor?

Program önce kurallara uyan dolu bir tahtayla başlar. Bu tahtanın satırlarını kendi üçlü grupları içinde, üçlü grupları da kendi aralarında karıştırır. Aynısını sütunlara da uygular, en son rakamları birbirleriyle yer değiştirir. Bu işlemlerin hiçbiri sudoku kurallarını bozmadığı için sonuç her seferinde geçerli ama farklı bir tahta olur. Ardından zorluğa göre rastgele hücreleri boşaltır.

## Çözüm nasıl bulunuyor?

İpucu ve Çöz butonları aynı çözücüyü kullanır. Çözücü geri izleme (backtracking) yöntemiyle çalışır. Her adımda boş hücrelerin hangi rakamları alabileceğini hesaplar ve en az seçeneği olan hücreden başlar. O hücreye uygun rakamları sırayla dener. Bir yerde hiçbir rakam uymazsa son denemeyi geri alıp bir önceki hücreye döner.

Çözücü önce senin yazdığın rakamları da hesaba katarak tahtayı çözmeye çalışır. Böylece verdiği ipucu senin doğru hamlelerinle çelişmez. Yazdığın rakamlarla bulmaca çözülemiyorsa yalnızca hazır verilen rakamlardan yola çıkar.

## English

A desktop sudoku game built with Tkinter. Every game starts with a freshly generated puzzle. A backtracking solver powers the hint and auto-solve buttons. Install with `pip install -e .` and run `sudoku`.

## Lisans

MIT
