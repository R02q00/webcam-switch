import time
import tkinter as tk
from tkinter import filedialog
from tkinter import *
from tkinter import messagebox
from tkinter.messagebox import showinfo
from PIL import Image, ImageTk
import sys
import os
import cv2
import customtkinter as ctk
from datetime import datetime
import tempfile
root=tk.Tk()
var=IntVar()
cdn=False
class webkap:
    def __init__(self,window):
        file_path=os.path.dirname(os.path.realpath(__file__))
        self.navicon= ImageTk.PhotoImage(Image.open(file_path+"./images/menu.png").resize((32,32)))
        self.close_icon=ImageTk.PhotoImage(Image.open(file_path+"./images/movtop.png").resize((35,35)))
        self.video_icon=ctk.CTkImage(Image.open(file_path+"./images/video.png"),size=(35,35))
        self.cam_icon=ctk.CTkImage(Image.open(file_path+"./images/camera.png"),size=(35,35))
        self.pause_icon=ctk.CTkImage(Image.open(file_path+"./images/pause.png"),size=(35,35))
        color1='#fdfdfb'#blanc
        color0='#1C274C'#blue
        self.recording = False
        self.clignote = False
        
        self.window=window
        self.window.title('WEBCAM-SWITCH')
        self.window.config(bg='white')
        self.window.geometry("1000x650")
        self.window.resizable(False,False)
        self.window.wm_iconbitmap(self.resource_path("images/desktop.ico"))
        self.window.protocol("WM_DELETE_WINDOW", self.fermer_webkap)
        self.header=tk.Frame(window, background=color0)
        self.header.pack(side='top',fill="x")
        self.navbtn=tk.Button(self.header, text='Option', image=self.navicon,bg=color0,foreground=color1,bd=0,
                              padx=10,compound="left",font=('Arial',10,'bold'), command=self.deroler_menu)
        self.navbtn.pack(side='left',padx=3)
        
        self.menu=tk.Frame(window, width=200, height=550,bg=color0)
        self.closemenu=tk.Button(self.menu, image=self.close_icon,bd=0,bg=color0,
                                 command=self.deroler_menu).place(x=170,y=0)
        self.menu.place(y=-550, x=0)
        self.label1=tk.Label(self.menu, text='Camera',bg=color0,fg=color1,font=('Arial',10,'bold')).place(x=10,y=50)
        
        self.indices_cameras= self.detecter_cameras()
        self.camera_index = tk.IntVar()
        self.camera_index.set(0)
        
        if not self.indices_cameras:
            print("Accune camera disponible")
        for i in self.indices_cameras:
            Radiobutton(self.menu, text=f"Caméra {i}",
                        variable=self.camera_index, value=i, pady=5,
                        background=color0, fg=color1,selectcolor="green",
                        command=self.basculer_cam).place(x=10, y=90 + i*30, anchor='w')
            
        self.conteneur=tk.Frame(self.window,bg=color1)
        self.canvas=tk.Canvas(self.conteneur, width=750, height=480)
        self.canvas1=tk.Canvas(self.conteneur, width=750, height=16 , bg=color1)
        self.point = self.canvas1.create_oval(5, 5, 15, 15, fill="", outline="")  #point clignotant
        self.text = self.canvas1.create_text(35, 10,text="video", fill="", font=("Helvetica", 10)) #text marquage
        self.canvas1.pack(anchor='w')
        self.canvas.pack()
        self.conteneur.place(x=100,y=50)
        
        self.footer=tk.Frame(self.conteneur, bg=color1)
        self.btn1=ctk.CTkButton(master=self.footer, text=' Photo', image=self.cam_icon,corner_radius=15,
                            compound='left',width=30,height=30,fg_color=color0,hover_color=color0,
                            font=('Arial',15),
                            command=self.capture_image)
        self.btn1.pack(side='left', padx=10, pady=10)
        self.btn2=ctk.CTkButton(master=self.footer, text='Video', image=self.video_icon,corner_radius=15,
                            compound='left',width=30,height=30,fg_color=color0,hover_color=color0,
                            font=('Arial',15),
                            command=self.capture_video)
        self.btn2.pack(side='left', padx=10, pady=10)
        self.footer.pack(pady=10)
        self.webcam = cv2.VideoCapture(self.camera_index.get())
        self.image_via_webcam= None
        self.out = None 
        self.demarrer_cam()
    def detecter_cameras(self):
        index = 0
        indices_disponibles = []
        camera_par_defaut=None
        while True:
            self.webcam= cv2.VideoCapture(index)
            try:
                if self.webcam.isOpened():
                    indices_disponibles.append(index)
                    if index==0:
                        camera_par_defaut=index
                else:
                    break
            finally:
                self.webcam.release()
            index += 1
            
        if camera_par_defaut is not None:
            print(f"Caméra par défaut détectée à l'indice : {camera_par_defaut}")
        else:
            print("Accune camera par defaut")
        print(f"Indices des caméras détectées : {indices_disponibles}")
        
        return indices_disponibles
    def demarrer_cam(self):
        ret,frame=self.webcam.read()
        if ret:
            if self.recording:
                self.out.write(frame)
            self.curent_image=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
            self.curent_image = self.curent_image.resize((750, 480), Image.LANCZOS)
            self.photo=ImageTk.PhotoImage(image=self.curent_image)
            self.canvas.create_image(0, 0, image=self.photo, anchor=tk.NW)
        self.window.after(15,self.demarrer_cam)     
    def deroler_menu(self):
        global cdn
        if cdn:
            for y in range(551):
                self.menu.place(y=-y, x=0)
                self.conteneur.place(x=100, y=50)
                self.header.update()
            cdn = False
        else:
            for y in range(-550, 1):
                self.menu.place(y=y, x=0)
                self.conteneur.place(x=200, y=50)
                self.header.update()
            cdn = True
    def clignotant(self):
        if self.clignote:
            current_color = self.canvas1.itemcget(self.point, "fill")
            new_color = "red" if current_color == "white" else "white"
            self.canvas1.itemconfig(self.point, fill=new_color)
            self.window.after(500, self.clignotant)   
    def basculer_cam(self):
        try:
            if self.webcam.isOpened():
                self.webcam.release()
                time.sleep(0.5)
            index = self.camera_index.get()
            self.webcam = cv2.VideoCapture(index)
            if not self.webcam.isOpened():
                print(f"Impossible d'ouvrir la caméra avec l'index {index}")
        except Exception as e:
            print(f"Erreur lors de la bascule de la caméra : {e}")   
    def capture_image(self):
        if self.curent_image is not None:
            initial_dir = os.path.expanduser("~/Desktop")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"IMAGE_{timestamp}.jpg"
            file_path = os.path.join(initial_dir, filename)
            file_path = filedialog.asksaveasfilename(defaultextension=".jpg", 
                    filetypes=[("JPEG files", "*.jpg"), ("All files", "*.*")],
                    initialdir=initial_dir,
                    initialfile=filename,
                    title="Enregistrer image sous:")
        if file_path:
            self.curent_image.save(file_path)
            os.startfile(file_path)
    def capture_video(self):
        if self.btn2.cget('text') == 'Video':
            self.temp_video_file = tempfile.NamedTemporaryFile(suffix=".avi", delete=False)
            self.btn2.configure(image=self.pause_icon, text='Play')
            self.recording = True
            self.clignote = True
            self.canvas1.itemconfig(self.point, fill="white", outline="white")  # Rendre le point visible
            self.canvas1.itemconfig(self.text, fill="black")  # Rendre le texte visible
            self.clignotant()
            self.out = cv2.VideoWriter(self.temp_video_file.name, cv2.VideoWriter_fourcc(*'XVID'), 20.0, (640, 480))
        else:
            self.btn2.configure(image=self.video_icon, text='Video')
            self.recording = False
            self.clignote = False
            self.canvas1.itemconfig(self.point, fill="", outline="")  # Rendre le point invisible
            self.canvas1.itemconfig(self.text, fill="")  # Rendre le texte invisible

            self.out.release()
            initial_dir = os.path.expanduser("~/Videos")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"VIDEO_{timestamp}.avi"
            file_path = filedialog.asksaveasfilename(defaultextension=".avi", 
                                                    filetypes=[("AVI files", "*.avi"), ("All files", "*.*")],
                                                    initialdir=initial_dir,
                                                    initialfile=filename,
                                                    title="Enregistrer vidéo sous:")
            if file_path:
                with open(self.temp_video_file.name, 'rb') as temp_file:
                    with open(file_path, 'wb') as final_file:
                        final_file.write(temp_file.read())
                messagebox.showinfo('Message', 'Enregistrement vidéo réussi')
            os.remove(self.temp_video_file.name)
    
    def resource_path(self, relative_path):
        """ Obtenir le chemin absolu du fichier ressource, fonctionne pour PyInstaller avec --onefile """
        try:
            # PyInstaller crée un fichier temporaire dans _MEIPASS
            base_path = sys._MEIPASS
        except AttributeError:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)
    def fermer_webkap(self):
        if self.recording:
            self.out.release()
        self.webcam.release()
        cv2.destroyAllWindows()
        self.window.quit()    
app=webkap(root)

root.mainloop()