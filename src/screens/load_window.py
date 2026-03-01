import sys
import subprocess

class FileDialog:
    @staticmethod
    def open_file(title="Open File", filetypes=(("All Files", "*.*"),)):
        if sys.platform == 'darwin':
            return FileDialog._open_file_macos(title, filetypes)
        else:
            return FileDialog._open_file_tk(title, filetypes)
    
    @staticmethod
    def save_file(title="Save File", defaultextension='', filetypes=(("All Files", "*.*"),)):
        if sys.platform == 'darwin':
            return FileDialog._save_file_macos(title, filetypes)
        else:
            return FileDialog._save_file_tk(title, defaultextension, filetypes)
        
    @staticmethod
    def _open_file_macos(title, filetypes):
        extensions = FileDialog._extract_extensions(filetypes)

        if extensions:
            ext_list = ",".join(f'"{ext}"' for ext in extensions)
            script = f'''
            set chosenFile to choose file with prompt "{title}" of type {{{ext_list}}}
            POSIX path of chosenFile
            '''
        else:
            script = f'''
            set chosenFile to choose file with prompt "{title}"
            POSIX path of chosenFile
            '''
        
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return None
        
        return result.stdout.strip()
    
    def _save_file_macos(title, filetypes):
        script = f'''
        set chosenFile to choose file name with prompt "{title}"
        POSIX path of chosenFile
        '''

        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return None
        
        return result.stdout.strip()
    
    @staticmethod
    def _open_file_tk(title, filetypes):
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost',True)

        path = filedialog.askopenfilename(
            title=title,
            filetypes=filetypes
        )

        root.destroy()
        return path or None
    
    @staticmethod
    def _save_file_tk(title, defaultextension, filetypes):
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost',True)

        path = filedialog.asksaveasfilename(
            title=title,
            defaultextension=defaultextension,
            filetypes=filetypes
        )

        root.destroy
        return path or None
    
    def _extract_extensions(filetypes):
        extensions = []
        for _, pattern in filetypes:
            parts = pattern.split()
            for part in parts:
                if part.startswith("*."):
                    extensions.append(part.replace("*.", ""))
        return extensions