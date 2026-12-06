
import os
import shutil
from pathlib import Path

from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup


# =================================
# KONFIGURASI
# =================================

ROOT = Path("/storage/emulated/0")

OUTPUT = ROOT / "Dokumen_Terorganisir"

Window.clearcolor = (0.04, 0.06, 0.10, 1)

KATEGORI = {
    "PDF": [".pdf"],
    "Word": [".doc", ".docx", ".odt"],
    "Excel": [".xls", ".xlsx", ".csv", ".ods"],
    "PowerPoint": [".ppt", ".pptx", ".odp"],
    "Teks": [".txt", ".rtf", ".md", ".log"],
    "Ebook": [".epub", ".mobi"],
}

# Folder yang tidak dipindai
FOLDER_DILINDUNGI = {
    "Android",
    "Dokumen_Terorganisir",
    ".thumbnails",
    ".trash",
    ".trashed"
}


# =================================
# APLIKASI
# =================================

class DocumentOrganizer(App):

    def build(self):

        self.title = "Smart Document Organizer"

        self.files = []
        self.errors = 0

        main = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(10)
        )

        main.add_widget(Label(
            text="[b]SMART DOCUMENT ORGANIZER[/b]",
            markup=True,
            font_size="22sp",
            size_hint_y=None,
            height=dp(55)
        ))

        main.add_widget(Label(
            text="Pengatur dokumen seluruh penyimpanan",
            size_hint_y=None,
            height=dp(30)
        ))

        self.status = Label(
            text="Siap memindai penyimpanan",
            size_hint_y=None,
            height=dp(40)
        )

        main.add_widget(self.status)

        self.statistik = Label(
            text="Dokumen ditemukan: 0",
            size_hint_y=None,
            height=dp(30)
        )

        main.add_widget(self.statistik)

        scan = Button(
            text="SCAN SELURUH DOKUMEN",
            size_hint_y=None,
            height=dp(52),
            background_normal="",
            background_color=(0.1, 0.35, 0.8, 1)
        )

        scan.bind(on_press=self.scan)
        main.add_widget(scan)

        organize = Button(
            text="RAPIKAN SEMUA DOKUMEN",
            size_hint_y=None,
            height=dp(52),
            background_normal="",
            background_color=(0.05, 0.55, 0.3, 1)
        )

        organize.bind(on_press=self.confirm)
        main.add_widget(organize)

        main.add_widget(Label(
            text="[b]HASIL PEMINDAIAN[/b]",
            markup=True,
            size_hint_y=None,
            height=dp(30)
        ))

        scroll = ScrollView()

        self.result = Label(
            text="Belum ada pemindaian",
            size_hint_y=None,
            halign="left",
            valign="top",
            font_size="12sp"
        )

        self.result.bind(
            texture_size=self.result.setter("size")
        )

        self.result.bind(
            width=lambda obj, value:
            setattr(obj, "text_size", (value, None))
        )

        scroll.add_widget(self.result)
        main.add_widget(scroll)

        main.add_widget(Label(
            text="Hasil akan disimpan di Dokumen_Terorganisir",
            size_hint_y=None,
            height=dp(35),
            font_size="10sp"
        ))

        return main

    # =================================
    # MENENTUKAN KATEGORI
    # =================================

    def get_category(self, file):

        ext = file.suffix.lower()

        for category, extensions in KATEGORI.items():

            if ext in extensions:
                return category

        return None

    # =================================
    # SCAN SELURUH PENYIMPANAN
    # =================================

    def scan(self, instance):

        self.files = []
        self.errors = 0

        self.status.text = "Sedang memindai..."

        if not ROOT.is_dir():

            self.status.text = "Penyimpanan tidak ditemukan!"
            return

        for current, dirs, filenames in os.walk(
            ROOT,
            topdown=True,
            followlinks=False,
            onerror=lambda error: self.count_error()
        ):

            current_path = Path(current)

            # Hindari folder tujuan dan folder sistem
            dirs[:] = [
                d for d in dirs
                if d not in FOLDER_DILINDUNGI
                and not d.startswith(".")
                and not (current_path / d).is_symlink()
            ]

            for filename in filenames:

                file = current_path / filename

                try:

                    if file.is_symlink():
                        continue

                    category = self.get_category(file)

                    if category is not None:
                        self.files.append((file, category))

                except OSError:
                    self.errors += 1

        hasil = []

        for file, category in self.files[:150]:

            hasil.append(
                "[" + category + "]\n"
                + str(file.relative_to(ROOT))
            )

        if len(self.files) > 150:

            hasil.append(
                "\n... dan "
                + str(len(self.files) - 150)
                + " dokumen lainnya."
            )

        self.result.text = (
            "\n\n".join(hasil)
            if hasil else "Tidak ada dokumen ditemukan."
        )

        self.statistik.text = (
            "Dokumen ditemukan: "
            + str(len(self.files))
        )

        self.status.text = (
            "Scan selesai | Folder tidak terbaca: "
            + str(self.errors)
        )

    def count_error(self):
        self.errors += 1

    # =================================
    # MENCEGAH FILE TERTIMPA
    # =================================

    def safe_name(self, target):

        if not target.exists():
            return target

        nomor = 1

        while True:

            new_target = target.with_name(
                target.stem
                + "_"
                + str(nomor)
                + target.suffix
            )

            if not new_target.exists():
                return new_target

            nomor += 1

    # =================================
    # KONFIRMASI
    # =================================

    def confirm(self, instance):

        if not self.files:

            self.status.text = "Scan dokumen terlebih dahulu!"
            return

        content = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10)
        )

        content.add_widget(Label(
            text=(
                "Ditemukan "
                + str(len(self.files))
                + " dokumen.\n\n"
                "Dokumen akan dipindahkan ke "
                "Dokumen_Terorganisir.\n\n"
                "Pastikan kamu sudah memeriksa daftar file."
            )
        ))

        popup = Popup(
            title="Konfirmasi Pemindahan",
            content=content,
            size_hint=(0.9, 0.48)
        )

        yes = Button(
            text="YA, PINDAHKAN",
            size_hint_y=None,
            height=dp(45)
        )

        no = Button(
            text="BATAL",
            size_hint_y=None,
            height=dp(45)
        )

        yes.bind(
            on_press=lambda x: self.organize(popup)
        )

        no.bind(on_press=popup.dismiss)

        content.add_widget(yes)
        content.add_widget(no)

        popup.open()

    # =================================
    # MEMINDAHKAN DOKUMEN
    # =================================

    def organize(self, popup):

        popup.dismiss()

        success = 0
        failed = 0

        try:

            OUTPUT.mkdir(
                parents=True,
                exist_ok=True
            )

        except OSError:

            self.status.text = "Tidak bisa membuat folder tujuan!"
            return

        for source, category in self.files:

            # Pastikan file masih berada di penyimpanan
            if not source.exists():
                failed += 1
                continue

            destination_folder = OUTPUT / category

            try:

                destination_folder.mkdir(
                    parents=True,
                    exist_ok=True
                )

                destination = self.safe_name(
                    destination_folder / source.name
                )

                shutil.move(
                    str(source),
                    str(destination)
                )

                success += 1

            except (OSError, shutil.Error):

                failed += 1

        self.files = []

        self.result.text = (
            "PEMINDAHAN SELESAI\n\n"
            "Berhasil: " + str(success)
            + "\nGagal: " + str(failed)
            + "\n\nLokasi hasil:\n"
            + str(OUTPUT)
        )

        self.statistik.text = (
            "Berhasil: " + str(success)
            + " | Gagal: " + str(failed)
        )

        self.status.text = "Proses selesai!"


if __name__ == "__main__":

    DocumentOrganizer().run()
