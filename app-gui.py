import os
import re
from Detector import main_app
from create_classifier import train_classifer
from create_dataset import start_capture
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox,PhotoImage, simpledialog
# import subprocess
names = set()

def is_valid_username(name):
    """
    Chỉ cho phép: a-z, A-Z, 0-9, _
    Không cho phép dấu tiếng Việt, khoảng trắng, ký tự đặc biệt
    """
    pattern = r'^[A-Za-z0-9_]+$'
    return re.match(pattern, name) is not None

class MainUI(tk.Tk):
    def __init__(self, *args, **kwargs):
        tk.Tk.__init__(self, *args, **kwargs)
        global names
        with open("nameslist.txt", "r") as f:
            for line in f:
                line = line.strip()
                if ":" in line:
                    username, _ = line.split(":", 1)
                    names.add(username)
        self.title_font = tkfont.Font(family='Helvetica', size=16, weight="bold")
        self.title("Face Recognizer")
        self.resizable(False, False)
        self.geometry("500x250")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.active_name = None
        container = tk.Frame(self)
        container.grid(sticky="nsew")
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        self.frames = {}
        for F in (StartPage, PageOne, PageTwo, PageThree, PageFour):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        self.show_frame("StartPage")

    def show_frame(self, page_name):
            frame = self.frames[page_name]
            frame.tkraise()

    def on_closing(self):
        if messagebox.askokcancel("Quit", "Are you sure?"):
            self.destroy()


class StartPage(tk.Frame):
        def __init__(self, parent, controller):
            tk.Frame.__init__(self, parent)
            self.controller = controller
            render = PhotoImage(file='homepagepic.png')
            img = tk.Label(self, image=render)
            img.image = render
            img.grid(row=0, column=1, rowspan=4, sticky="nsew")
            label = tk.Label(self, text="Home Page", font=self.controller.title_font,fg="#263942")
            label.grid(row=0, sticky="ew")
            
            button1 = tk.Button(self, text="Sign up", fg="#ffffff", bg="#263942",command=lambda: self.controller.show_frame("PageOne"))
            button2 = tk.Button(self, text="Check a User", fg="#ffffff", bg="#263942",command=lambda: self.controller.show_frame("PageTwo"))
            button3 = tk.Button(self, text="Quit", fg="#263942", bg="#ffffff", command=self.on_closing)
            
            button1.grid(row=1, column=0, ipady=3, ipadx=7)
            button2.grid(row=2, column=0, ipady=3, ipadx=2)
            button3.grid(row=3, column=0, ipady=3, ipadx=32)


        def on_closing(self):
            if messagebox.askokcancel("Quit", "Are you sure?"):
                self.controller.destroy()


class PageOne(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        
        tk.Label(self, text="Enter the name", fg="#263942", font='Helvetica 12 bold').grid(row=0, column=0, pady=10, padx=5)
        self.user_name = tk.Entry(self, borderwidth=3, bg="lightgrey", font='Helvetica 11')
        self.user_name.grid(row=0, column=1, pady=10, padx=10)
        
        tk.Label(self, text="Enter password", fg="#263942", font='Helvetica 12 bold').grid(row=1, column=0, pady=10, padx=5)
        self.password = tk.Entry(self, borderwidth=3, bg="lightgrey", font='Helvetica 11', show="*")
        self.password.grid(row=1, column=1, pady=10, padx=10)

        self.buttoncanc = tk.Button(self, text="Cancel", bg="#ffffff", fg="#263942", command=lambda: controller.show_frame("StartPage"))
        self.buttonext = tk.Button(self, text="Next", fg="#ffffff", bg="#263942", command=self.start_training)
        self.buttonclear = tk.Button(self, text="Clear", command=self.clear, fg="#ffffff", bg="#263942")
        
        self.buttoncanc.grid(row=2, column=0, pady=20, ipadx=10, ipady=5)
        self.buttonext.grid(row=2, column=1, pady=20, ipadx=10, ipady=5)
        self.buttonclear.grid(row=2, column=2, pady=20, ipadx=10, ipady=5)
    
    def start_training(self):
        global names
        username = self.user_name.get().strip()
        password = self.password.get().strip()

        if username == "None" or len(username) == 0:
            messagebox.showerror("Error", "Name cannot be empty!")
            return

        # KIỂM TRA TÊN CÓ DẤU / KÝ TỰ ĐẶC BIỆT
        if not is_valid_username(username):
            messagebox.showerror(
                "Invalid name",
                "Username must NOT contain accents or special characters.\n"
                "Allowed: a-z, A-Z, 0-9, underscore (_)\n\n"
                "Example: user, user123, user_01"
            )
            return

        if username in names:
            messagebox.showerror("Error", "User already exists!")
            return

        if len(password) == 0:
            messagebox.showerror("Error", "Password cannot be empty!")
            return

        # Ghi username và password
        with open("nameslist.txt", "a", encoding="utf-8") as f:
            f.write(f"{username}:{password}\n")

        names.add(username)
        self.controller.active_name = username
        self.controller.frames["PageTwo"].refresh_names()
        self.controller.show_frame("PageThree")
      
    def clear(self):
        self.user_name.delete(0, 'end')
        self.password.delete(0, 'end')


class PageTwo(tk.Frame):

    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        global names
        self.controller = controller
        tk.Label(self, text="Select a username", fg="#263942", font='Helvetica 12 bold').grid(row=0, column=0, padx=10, pady=10)
        self.menuvar = tk.StringVar(self)
        self.menuvar.set("Select name")
        self.dropdown = tk.OptionMenu(self, self.menuvar, "Select name")
        self.dropdown.config(bg="lightgrey")
        self.dropdown["menu"].config(bg="lightgrey")
        self.dropdown.grid(row=0, column=1, ipadx=8, padx=10, pady=10)

        self.buttoncanc = tk.Button(self, text="Cancel", command=lambda: controller.show_frame("StartPage"), bg="#ffffff", fg="#263942")
        self.buttonext = tk.Button(self, text="Next", command=self.next_foo, fg="#ffffff", bg="#263942")
        self.buttonclear = tk.Button(self, text="Clear", command=self.clear, fg="#ffffff", bg="#263942")

        self.buttoncanc.grid(row=1, ipadx=5, ipady=4, column=0, pady=10)
        self.buttonext.grid(row=1, ipadx=5, ipady=4, column=1, pady=10)
        self.buttonclear.grid(row=1, ipadx=5, ipady=4, column=2, pady=10)

    def next_foo(self):
        selected_name = self.menuvar.get()
        if not selected_name or selected_name == "Select name":
            messagebox.showerror("ERROR", "Please select a valid name!")
            return

        self.controller.active_name = selected_name
        print(f"[DEBUG] User selected: {self.controller.active_name}")
        self.controller.show_frame("PageFour")

    def clear(self):
        self.menuvar.set("Select name")

    def refresh_names(self):
        global names
        self.menuvar.set("Select name")
        self.dropdown['menu'].delete(0, 'end')
        for name in names:
            self.dropdown['menu'].add_command(label=name, command=tk._setit(self.menuvar, name))
        print(f"[DEBUG] Name list updated: {names}")


class PageThree(tk.Frame):

    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.numimglabel = tk.Label(self, text="Number of images captured = 0", font='Helvetica 12 bold', fg="#263942")
        self.numimglabel.grid(row=0, column=0, columnspan=2, sticky="ew", pady=10)
        self.capturebutton = tk.Button(self, text="Capture Data Set", fg="#ffffff", bg="#263942", command=self.capimg)
        self.trainbutton = tk.Button(self, text="Train The Model", fg="#ffffff", bg="#263942",command=self.trainmodel)
        self.capturebutton.grid(row=1, column=0, ipadx=5, ipady=4, padx=10, pady=20)
        self.trainbutton.grid(row=1, column=1, ipadx=5, ipady=4, padx=10, pady=20)

    def capimg(self):
        self.numimglabel.config(text=str("Captured Images = 0 "))
        messagebox.showinfo("INSTRUCTIONS", "We will Capture 300 pic of your Face.")
        x = start_capture(self.controller.active_name)
        self.controller.num_of_images = x
        self.numimglabel.config(text=str("Number of images captured = "+str(x)))

    def trainmodel(self):
        if self.controller.num_of_images < 300:
            messagebox.showerror("ERROR", "Not enough Data, Capture at least 300 images!")
            return
        train_classifer(self.controller.active_name)
        messagebox.showinfo("SUCCESS", "The model has been successfully trained!")
        self.controller.show_frame("PageFour")


class PageFour(tk.Frame):

    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        label = tk.Label(self, text="Face Recognition", font='Helvetica 16 bold')
        label.grid(row=0,column=0, sticky="ew")
        
        button1 = tk.Button(self, text="Face Recognition", command=self.openwebcam, fg="#ffffff", bg="#263942")
        button4 = tk.Button(self, text="Go to Home Page", command=lambda: self.controller.show_frame("StartPage"), bg="#ffffff", fg="#263942")
        
        button1.grid(row=1,column=0, sticky="ew", ipadx=5, ipady=4, padx=10, pady=10)
        button4.grid(row=1,column=1, sticky="ew", ipadx=5, ipady=4, padx=10, pady=10)

    def openwebcam(self):
        if not self.controller.active_name:
            messagebox.showerror("Error", "No username selected! Please select one in 'Check a User'")
            return

        name = self.controller.active_name.strip()
        print(f"[DEBUG] active_name: '{name}'")

        if not name or name == "None":
            messagebox.showerror("Error", "Invalid username! Please reselect.")
            return

        classifier_path = os.path.join("data", "classifiers", f"{name}_classifier.xml")
        if not os.path.exists(classifier_path):
            messagebox.showerror("Error", f"Classifier file not found: {classifier_path}")
            return

        try:
            result = main_app(name)

            if result:
                messagebox.showinfo("Success", f"Successfully recognized {name.upper()}")
                # subprocess.run(["/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession", "-suspend"])

            else:
                # Nhập mật khẩu nếu không nhận diện được
                password = simpledialog.askstring("Authentication", f"Could not recognize {name.upper()}.\nPlease enter your password:", show='*')

                if password and self.check_password(name, password):
                    messagebox.showinfo("Success", f"Password authentication successful for {name.upper()}")
                    # subprocess.run(["/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession", "-suspend"])
                else:
                    messagebox.showerror("Failed", "Incorrect password or cancelled.")
        except Exception as e:
            messagebox.showerror("Error", f"Error while accessing webcam: {e}")

    def check_password(self, name, password):
        try:
            with open("nameslist.txt", "r", encoding="utf-8") as file:
                for line in file:
                    line = line.strip()
                    if not line or ":" not in line:
                        continue
                    username, pw = line.split(":", 1)
                    if username.strip().lower() == name.lower() and pw.strip() == password:
                        return True
        except FileNotFoundError:
            messagebox.showerror("Error", "Password file not found: nameslist.txt")
        return False
    
app = MainUI()
app.iconphoto(True, tk.PhotoImage(file='icon.ico'))
app.mainloop()
