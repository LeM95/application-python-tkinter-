from tkinter import *
import sqlite3
from tkinter import messagebox
from tkinter import ttk
import tkinter.font as tkFont
import tkinter.ttk as ttk
from tkcalendar import *

"""base de donnée idée deco """

bd = sqlite3.connect("IDDECO.db")
cur = bd.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS client (idclient INTEGER PRIMARY KEY AUTOINCREMENT ,nom TEXT,numero TEXT,mail TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS plaque (id_plaque INTEGER PRIMARY KEY AUTOINCREMENT ,nom_plaque TEXT,quantiter_dispo TEXT,quantiter_vendu INT,casser INT,prix INT)")
cur.execute("CREATE TABLE IF NOT EXISTS tasseaux (id_tasseaux INTEGER PRIMARY KEY AUTOINCREMENT ,couleurTasseaux TEXT,quantiter_dispo TEXT,quantiter_vendu INT,prix INT)")
cur.execute("CREATE TABLE IF NOT EXISTS historique_vente (id_vente INTEGER PRIMARY KEY AUTOINCREMENT ,idclient INTEGER,id_plaque INT,couleurTasseaux TEXT,date TEXT,quantiter_tasseaux INT,quantiter_plaque INT,prix_total INT,FOREIGN KEY(idclient) REFERENCES client(idclient),FOREIGN KEY(couleurTasseaux) REFERENCES tasseaux(couleurTasseaux),FOREIGN KEY(id_plaque) REFERENCES plaque(id_plaque))")
cur.execute("CREATE TABLE IF NOT EXISTS reservation_installation (id_installation INTEGER PRIMARY KEY AUTOINCREMENT ,idclient INTEGER,type_installation TEXT,support_Tv TEXT,date TEXT,acompte INT,prix INT,FOREIGN KEY(idclient) REFERENCES client(idclient))")
cur.execute("CREATE TABLE IF NOT EXISTS installation_attente (idattente INTEGER PRIMARY KEY AUTOINCREMENT, tel TEXT,ville TEXT,nbr_T INT,nbr_p INT,support_tv TEXT,Prix INT,commentaire TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS livraison (idclient INTEGER,date_livraison TEXT,adresse TEXT,id_vente INT,FOREIGN KEY(idclient) REFERENCES client(idclient),FOREIGN KEY(id_vente) REFERENCES historique_vente(id_vente))")
bd.commit(),

                
from tkinter import messagebox, ttk
from datetime import datetime
import calendar

import tkinter as tk

class ReservationCalendar:
    def __init__(self, parent_frame):
        self.frame = parent_frame
        self.db = DatabaseManager()

        # Variables pour gérer l'année et le mois en cours
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month

        # Créer le cadre du calendrier
        self.calendar_frame = tk.Frame(self.frame)
        self.calendar_frame.pack(pady=20)

        # Boutons de navigation
        self.nav_frame = tk.Frame(self.frame)
        self.nav_frame.pack()

        tk.Button(self.nav_frame, text="Mois précédent", command=lambda: self.change_month(-1)).pack(side=tk.LEFT, padx=10)
        tk.Button(self.nav_frame, text="Mois suivant", command=lambda: self.change_month(1)).pack(side=tk.LEFT, padx=10)

        # Afficher le calendrier initial
        self.display_calendar()

    def fetch_reservations(self):
        """Récupère toutes les réservations depuis la base de données."""
        return self.db.fetch_reservations()

    def display_calendar(self):
        """Affiche le calendrier pour le mois et l'année actuels."""
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()

        # Titre avec le mois et l'année
        tk.Label(self.calendar_frame, text=f"{calendar.month_name[self.current_month]} {self.current_year}",
                 font=("Arial", 16)).grid(row=0, column=0, columnspan=7)

        # Jours de la semaine
        days = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
        for i, day in enumerate(days):
            tk.Label(self.calendar_frame, text=day, font=("Arial", 10, "bold")).grid(row=1, column=i)

        # Récupérer les réservations
        reservations = self.fetch_reservations()

        # Afficher les dates
        cal = calendar.Calendar().monthdayscalendar(self.current_year, self.current_month)
        for row_idx, week in enumerate(cal, start=2):
            for col_idx, day in enumerate(week):
                if day != 0:  # Ignorer les cases vides
                    date = f"{self.current_year}-{self.current_month:02d}-{day:02d}"
                    is_reserved = date in reservations

                    btn = tk.Button(
                        self.calendar_frame, text=str(day),
                        bg="red" if is_reserved else "lightgray",
                        command=lambda d=date: self.handle_date_click(d)
                    )
                    btn.grid(row=row_idx, column=col_idx, padx=5, pady=5)

    def handle_date_click(self, date):
        """Ouvre une fenêtre pour afficher ou ajouter des informations pour une date."""
        popup = tk.Toplevel(self.frame)
        popup.title(f"Réservations pour {date}")

        reservations = self.fetch_reservations()
        current_reservation = reservations.get(date, {"price": "", "wall_type": "", "city": "", "description": ""})

        # Formulaire
        tk.Label(popup, text="Prix :").grid(row=0, column=0, pady=5, sticky="e")
        price_entry = tk.Entry(popup)
        price_entry.insert(0, current_reservation["price"])
        price_entry.grid(row=0, column=1, pady=5)

        tk.Label(popup, text="Type de mur :").grid(row=1, column=0, pady=5, sticky="e")
        wall_entry = tk.Entry(popup)
        wall_entry.insert(0, current_reservation["wall_type"])
        wall_entry.grid(row=1, column=1, pady=5)

        tk.Label(popup, text="Ville :").grid(row=2, column=0, pady=5, sticky="e")
        city_entry = tk.Entry(popup)
        city_entry.insert(0, current_reservation["city"])
        city_entry.grid(row=2, column=1, pady=5)

        tk.Label(popup, text="Description :").grid(row=3, column=0, pady=5, sticky="e")
        desc_entry = tk.Text(popup, width=30, height=5)
        desc_entry.insert("1.0", current_reservation["description"])
        desc_entry.grid(row=3, column=1, pady=5)

        # Bouton pour sauvegarder
        def save_reservation():
            price = price_entry.get()
            wall_type = wall_entry.get()
            city = city_entry.get()
            description = desc_entry.get("1.0", tk.END).strip()
            self.db.save_reservation(date, price, wall_type, city, description)
            messagebox.showinfo("Succès", f"Réservation enregistrée pour {date}.")
            popup.destroy()
            self.display_calendar()

        # Bouton pour réinitialiser
        def reset_reservation():
            self.db.delete_reservation(date)
            messagebox.showinfo("Succès", f"Réservation réinitialisée pour {date}.")
            popup.destroy()
            self.display_calendar()

        tk.Button(popup, text="Enregistrer", command=save_reservation).grid(row=4, column=0, pady=10)
        tk.Button(popup, text="Réinitialiser", command=reset_reservation).grid(row=4, column=1, pady=10)

    def change_month(self, offset):
        """Change le mois affiché."""
        self.current_month += offset
        if self.current_month > 12:
            self.current_month = 1
            self.current_year += 1
        elif self.current_month < 1:
            self.current_month = 12
            self.current_year -= 1
        self.display_calendar()
class App(Tk):
    def __init__(self):
        super().__init__()
        self.state('zoomed')
        self.configure(bg="#07033A")
        self.screen_width = self.winfo_screenwidth()
        self.screen_height = self.winfo_screenheight()
        self.compteur=False

        
        self.framebutton=Frame(self,width=(self.screen_width/6),height= int(self.screen_height-90),bg="#555278")
        self.framebutton.place(relx=0,rely=0,x=10,y=10)
        self.btnAccueil=Button(self.framebutton,text='Accueil',width=30,height=3,command=self.Accueil)
        self.btnAccueil.place(relx=0.5,rely=0.4,anchor=CENTER)
        self.btnLivraison=Button(self.framebutton,text='Livraison',width=30,height=3,command=self.Livraison)
        self.btnLivraison.place(relx=0.5,rely=0.5,anchor=CENTER)
        self.btnReservation=Button(self.framebutton,text='Reservation',width=30,height=3,command=self.Reservation)
        self.btnReservation.place(relx=0.5,rely=0.6,anchor=CENTER)
        self.btnInventaire=Button(self.framebutton,text='Inventaire',width=30,height=3,command=self.Inventaire)
        self.btnInventaire.place(relx=0.5,rely=0.7,anchor=CENTER)
        self.btnHistorique=Button(self.framebutton,text='Historique des Vente',width=30,height=3,command=self.Historique)
        self.btnHistorique.place(relx=0.5,rely=0.8,anchor=CENTER)
        
        self.title("IDEE DECO")
    def Accueil(self):
        if self.compteur==True:
            self.framebtnAccueil=Frame(self,width=1250,height=int(self.screen_height)-90,bg="#555278" )
            self.framebtnAccueil.place(x=20,relx=1/6,y=10)
            self.btnAccueil.config(bg='#07033A',fg='#ffffff')
            self.btnLivraison.config(bg='#ffffff',fg='#000000')
            self.btnReservation.config(bg='#ffffff',fg='#000000')
            self.btnInventaire.config(bg='#ffffff',fg='#000000')
            self.btnHistorique.config(bg='#ffffff',fg='#000000')
            self.btnajoutervente=Button(self.framebtnAccueil,width=30,height=3,text='Ajouter Vente',command=self.ajouter_vente)
            self.btnajoutervente.place(x=10,y=10)
            self.btnajouterlivraison=Button(self.framebtnAccueil,width=30,height=3,text='Ajouter Livraison',command=self.ajouter_livraison)
            self.btnajouterlivraison.place(x=-10,relx=1,y=10,anchor=NE)
            self.btnajouterinstallation=Button(self.framebtnAccueil,width=30,height=3,text='Ajouter Installation',command=self.ajouter_installation)
            self.btnajouterinstallation.place(relx=0.5,y=10,anchor=N)

        else:
            self.compteur=True
            return self.Accueil()

    def Livraison(self):
        if self.compteur==True:
            self.framebtnLivraison=Frame(self,width=1250,height=int(self.screen_height)-90,bg="#555278" )
            self.framebtnLivraison.place(x=20,relx=1/6,y=10)
            self.labelLivraison=Label(self.framebtnLivraison,text='Livraison')
            self.labelLivraison.place(relx=0.5,y=10)
            self.btnAccueil.config(bg='#ffffff',fg='#000000')
            self.btnLivraison.config(bg='#07033A',fg='#ffffff')
            self.btnReservation.config(bg='#ffffff',fg='#000000')
            self.btnInventaire.config(bg='#ffffff',fg='#000000')
            self.btnHistorique.config(bg='#ffffff',fg='#000000')
            self.car_headerlivraison = ['numero','ville','adresse de livraison','date de livraison','modele Plaque','quantiter P','couleur tasseaux','quantiter T','prix']
            self.treelivraison=ttk.Treeview(self.framebtnLivraison,columns=self.car_headerlivraison)
            self.treelivraison.place(relx=0.5,rely=0.5,anchor=CENTER)
            
            cur.execute('SELECT livraison.id_vente,numero,mail,adresse,date_livraison,id_plaque,quantiter_plaque,couleurTasseaux,quantiter_tasseaux,prix_total FROM livraison INNER JOIN client ON client.idclient=livraison.idclient INNER JOIN historique_vente ON livraison.id_vente=historique_vente.id_vente')
            self.livraisonliste=cur.fetchall()
            bd.commit()
            self.car_listlivraison=[]
            for i in self.livraisonliste:
                 self.car_listlivraison.append(i)
            for col in self.car_headerlivraison:
                self.treelivraison.heading(col, text=col.title(),command=lambda c=col: self.sortby(self.treelivraison, c, 0))
                self.treelivraison.column(col,width=tkFont.Font().measure(col.title()))
            for item in self.car_listlivraison:
                self.treelivraison.insert('', 'end',text=item[0],values=item[1:])
                # adjust column's width if necessary to fit each value
                for ix, val in enumerate(item[1:]):
                    col_w = tkFont.Font().measure(val)
                    if self.treelivraison.column(self.car_headerlivraison[ix],width=None)<col_w:
                        self.treelivraison.column(self.car_headerlivraison[ix], width=col_w)
            self.btnsuprimerlivraison=Button(self.framebtnLivraison,text="Supprimer une Livraison",font=("sans serif",15,"bold"),bg="#07033A",fg="#ffffff",command=self.suplivraison).place(relx=1,x=-20,y=10,anchor=NE)
        else:
            self.compteur=True
            return self.Livraison()
    def Reservation(self):
        if self.compteur==True:
            self.framebtnReservation=Frame(self,width=1250,height=int(self.screen_height)-90,bg="#555278" )
            self.framebtnReservation.place(x=20,relx=1/6,y=10)
            self.labelReservation=Label(self.framebtnReservation,text='Reservation')
            self.labelReservation.place(relx=0.5,y=10)
            self.btnAccueil.config(bg='#ffffff',fg='#000000')
            self.btnLivraison.config(bg='#ffffff',fg='#000000')
            self.btnReservation.config(bg='#07033A',fg='#ffffff')
            self.btnInventaire.config(bg='#ffffff',fg='#000000')
            self.btnHistorique.config(bg='#ffffff',fg='#000000')
            
            self.reservationattente=Button(self.framebtnReservation,text="Ajouter une Réservation en attente",command=self.ajouter_reservation_attente,font=("sans serif",15,"bold"),bg="#07033A",fg="#ffffff")
            self.reservationattente.place(x=35,rely=0.1)
            self.supreservationattente=Button(self.framebtnReservation,command=self.suprimerreservationattente,text="supprimer une reservation en attente",font=("sans serif",15,"bold"),bg="#07033A",fg="#ffffff")
            self.supreservationattente.place(relx=1,x=-35,rely=0.1,anchor=NE)
            cur.execute("SELECT * FROM installation_attente")
            bd.commit()
            self.car_listinstallationattente = cur.fetchall()
            self.car_headerInstallation_en_attente = ['Tél','ville','quantiter P','quantiter T','Support Tv','prix','commentaire']
            self.treeinstallationattente=ttk.Treeview(self.framebtnReservation,columns=self.car_headerInstallation_en_attente)
            self.treeinstallationattente.place(relx=0.5,rely=0.7,anchor=CENTER)
            for col in self.car_headerInstallation_en_attente:
                self.treeinstallationattente.heading(col, text=col.title(),command=lambda c=col: self.sortby(self.treeinstallationattente, c, 0))
                self.treeinstallationattente.column(col,width=tkFont.Font().measure(col.title()))
            for item in self.car_listinstallationattente:
                self.treeinstallationattente.insert('', 'end',text=item[0],values=item[1:])
                # adjust column's width if necessary to fit each value
                for ix, val in enumerate(item[1:]):
                    col_w = tkFont.Font().measure(val)
                    if self.treeinstallationattente.column(self.car_headerInstallation_en_attente[ix],width=None)<col_w:
                        self.treeinstallationattente.column(self.car_headerInstallation_en_attente[ix], width=col_w)
        else:
            self.compteur=True
            return self.Reservation()
        
    def ajouter_reservation_attente(self):
         self.toplevelattentereservation=Toplevel(self.framebtnReservation,width=700,height=600,bg='#07033A')
         self.buttonconfimerreservationattente=Button(self.toplevelattentereservation,command=self.confirmerbtnattenteinstallation,text="Mettre l'installation en attente",font=("sans serif",15,"bold"),bg="#07033A",fg="#ffffff")
         self.buttonconfimerreservationattente.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
         self.entry_att_tel=Entry(self.toplevelattentereservation)
         self.entry_att_ville=Entry(self.toplevelattentereservation)   
         self.entry_att_nbr_t=Entry(self.toplevelattentereservation)
         self.entry_att_nbr_p=Entry(self.toplevelattentereservation)
         self.entry_att_support_tv=ttk.Combobox(self.toplevelattentereservation,values=("Oui","Non"))  
         self.entry_att_prix=Entry(self.toplevelattentereservation)
         self.entry_att_commentaire=Entry(self.toplevelattentereservation)
         self.entry_att_tel.place(x=350,y=100,anchor=CENTER)
         self.entry_att_ville.place(x=350,y=150,anchor=CENTER)  
         self.entry_att_nbr_t.place(x=350,y=200,anchor=CENTER)
         self.entry_att_nbr_p.place(x=350,y=250,anchor=CENTER) 
         self.entry_att_support_tv.place(x=350,y=300,anchor=CENTER) 
         self.entry_att_prix.place(x=350,y=350,anchor=CENTER)
         self.entry_att_commentaire.place(x=350,y=400,anchor=CENTER)
         self.entry_att_teltxt=Label(self.toplevelattentereservation,text="Tel :",font=("sans serif",10,"bold"),bg="#07033A",fg="#ffffff")
         self.entry_att_villetxt=Label(self.toplevelattentereservation,text="Ville :",font=("sans serif",10,"bold"),bg="#07033A",fg="#ffffff")
         self.entry_att_nbr_ttxt=Label(self.toplevelattentereservation,text="Nombre Taseaux :",font=("sans serif",10,"bold"),bg="#07033A",fg="#ffffff")
         self.entry_att_nbr_ptxt=Label(self.toplevelattentereservation,text="Nombre Plaque :",font=("sans serif",10,"bold"),bg="#07033A",fg="#ffffff")
         self.entry_att_support_tvtxt=Label(self.toplevelattentereservation,text="Support Tv (Oui/Non) :",font=("sans serif",10,"bold"),bg="#07033A",fg="#ffffff")
         self.entry_att_prixtxt=Label(self.toplevelattentereservation,text="Prix :",font=("sans serif",10,"bold"),bg="#07033A",fg="#ffffff")
         self.entry_att_commentairetxt=Label(self.toplevelattentereservation,text="Commentaire :",font=("sans serif",10,"bold"),bg="#07033A",fg="#ffffff")
         self.entry_att_teltxt.place(x=350,y=75,anchor=CENTER)
         self.entry_att_villetxt.place(x=350,y=125,anchor=CENTER)
         self.entry_att_nbr_ttxt.place(x=350,y=175,anchor=CENTER)
         self.entry_att_nbr_ptxt.place(x=350,y=225,anchor=CENTER)
         self.entry_att_support_tvtxt.place(x=350,y=275,anchor=CENTER)
         self.entry_att_prixtxt.place(x=350,y=325,anchor=CENTER)
         self.entry_att_commentairetxt.place(x=350,y=375,anchor=CENTER)
         self.toplevelattentereservation.mainloop()
    def confirmerbtnattenteinstallation(self):
         self.informationattenteinstallation=(self.entry_att_tel.get(),self.entry_att_ville.get()  ,self.entry_att_nbr_t.get(),self.entry_att_nbr_p.get(),self.entry_att_support_tv.get(),self.entry_att_prix.get(),self.entry_att_commentaire.get())
         if self.entry_att_tel.get()==""or self.entry_att_ville.get()=="" or self.entry_att_nbr_t.get()=="" or self.entry_att_nbr_p.get() =="" or self.entry_att_support_tv.get() =="" or self.entry_att_prix.get() =="" or self.entry_att_commentaire.get()=="":
            messagebox.showerror("Erreur","veuillez remplir tout les champs")
         else:
            cur.execute("INSERT INTO installation_attente (tel ,ville ,nbr_T ,nbr_p ,support_tv ,Prix ,commentaire)VALUES(?,?,?,?,?,?,?) ",(self.informationattenteinstallation[0],self.informationattenteinstallation[1],self.informationattenteinstallation[2],self.informationattenteinstallation[3],self.informationattenteinstallation[4],self.informationattenteinstallation[5],self.informationattenteinstallation[6]))
            bd.commit   
            messagebox.showinfo("Reussi","Vous venez de rajouter une installation en attente ")
            self.toplevelattentereservation.destroy()
            self.Reservation()
    def suprimerreservationattente(self):
         self.toplevelsupinstallationattente=Toplevel(self.framebtnReservation,width=700,height=600,bg='#07033A')
         self.btnconfirmersupinstallationattente=Button(self.toplevelsupinstallationattente,command=self.btnsuprimerreservationattente,text="Supprimer l'installation en attente",font=("sans serif",15,"bold"),bg="#07033A",fg="#ffffff")
         self.btnconfirmersupinstallationattente.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
         cur.execute("SELECT * FROM installation_attente")
         self.recupinstallationattente=cur.fetchall()
         self.Comboboxreservation_attente=ttk.Combobox(self.toplevelsupinstallationattente,values=self.recupinstallationattente,width=100)
         self.Comboboxreservation_attente.place(relx=0.5,rely=0.5,anchor=CENTER)
         self.textsupinstallationattente=Label(self.toplevelsupinstallationattente,text="Selectionner l'installation en attente a suprimer",font=("sans serif",12,"bold"),bg="#07033A",fg="#ffffff")
         self.textsupinstallationattente.place(relx=0.5,rely=0.5,y=-50,anchor=CENTER)
         self.toplevelsupinstallationattente.mainloop()
    def btnsuprimerreservationattente(self):
         if self.Comboboxreservation_attente.get()=="":
              messagebox.showerror("Erreur","Selectionner une installation en attente a suprimer")
         else:
              cur.execute("DELETE FROM installation_attente WHERE idattente=? ",(self.Comboboxreservation_attente.get().split(" ",1)[0]))
              messagebox.showinfo("Reussi","Vous venez de suprimer l'installation en atttente ")
         self.Reservation()
         self.toplevelsupinstallationattente.destroy()
    def Historique(self):
        if self.compteur==True:
            self.framebtnHistorique=Frame(self,width=1250,height=int(self.screen_height)-90,bg="#555278" )
            self.framebtnHistorique.place(x=20,relx=1/6,y=10)
            self.labelHistorique=Label(self.framebtnHistorique,text='Historique')
            self.labelHistorique.place(relx=0.5,y=10)
            self.btnAccueil.config(bg='#ffffff',fg='#000000')
            self.btnLivraison.config(bg='#ffffff',fg='#000000')
            self.btnReservation.config(bg='#ffffff',fg='#000000')
            self.btnInventaire.config(bg='#ffffff',fg='#000000')
            self.btnHistorique.config(bg='#07033A',fg='#ffffff')
            self.framehistoriquevente=Frame(self.framebtnHistorique,width=1220,height=int(self.screen_height)-220)
            self.framehistoriquevente.place(y=(int(self.screen_height)-220)/1.5,relx=0.5,anchor=CENTER)
            
            cur.execute('SELECT * FROM historique_vente INNER JOIN client ON client.idclient = historique_vente.idclient')
            bd.commit()
            self.listevente=cur.fetchall()
            self.chiffreaffairett=0
            self.car_list=[]
            for i in self.listevente:
                self.chiffreaffairett=self.chiffreaffairett+i[7]
                self.car_list.append((i[0],i[9],i[10],i[11],i[2],i[6],i[3],i[5],i[4],i[7]))
            self.chiffretotal=Label(self.framehistoriquevente,width=15,height=2,bg='#07033A',text=str(self.chiffreaffairett)+'€',fg="#ffffff",font=("sans serif",15,"bold")).place(relx=0.5,rely=0.9,anchor=CENTER)
            self.btnsuprimervente=Button(self.framehistoriquevente,text="Supprimer une Vente",font=("sans serif",15,"bold"),bg="#07033A",fg="#ffffff",command=self.supvente).place(relx=1,x=-20,y=10,anchor=NE)
            self.car_header = ['nom','numero','ville','modele Plaque','quantiter P','couleur tasseaux','quantiter T','date','prix']
            self.tree=ttk.Treeview(self.framehistoriquevente,columns=self.car_header)
            self.tree.place(relx=0.5,rely=0.5,anchor=CENTER)
            for col in self.car_header:
                self.tree.heading(col, text=col.title(),command=lambda c=col: self.sortby(self.tree, c, 0))
                self.tree.column(col,width=tkFont.Font().measure(col.title()))
            for item in self.car_list:
                self.tree.insert('', 'end',text=item[0],values=item[1:])
                # adjust column's width if necessary to fit each value
                for ix, val in enumerate(item[1:]):
                    col_w = tkFont.Font().measure(val)
                    if self.tree.column(self.car_header[ix],width=None)<col_w:
                        self.tree.column(self.car_header[ix], width=col_w)
        else:
            self.compteur=True
            return self.Historique()
    def Inventaire(self):
        if self.compteur==True:
            self.framebtnInventaire=Frame(self,width=1250,height=int(self.screen_height)-90,bg="#555278" )
            self.framebtnInventaire.place(x=20,relx=1/6,y=10)
            self.btnAccueil.config(bg='#ffffff',fg='#000000')
            self.btnLivraison.config(bg='#ffffff',fg='#000000')
            self.btnReservation.config(bg='#ffffff',fg='#000000')
            self.btnInventaire.config(bg='#07033A',fg='#ffffff')
            self.btnHistorique.config(bg='#ffffff',fg='#000000')
            
            self.btnplaque=Button(self.framebtnInventaire,command=self.toplevelplaque,width=30,height=3,text='Plaque')
            self.btnplaque.place(x=10,y=10)
            self.btntasseaux=Button(self.framebtnInventaire,command=self.topleveltasseaux,width=30,height=3,text='Tasseaux')
            self.btntasseaux.place(x=-10,relx=1,y=10,anchor=NE)
            self.btnautre=Button(self.framebtnInventaire,width=30,height=3,text='Autre')
            self.btnautre.place(relx=0.5,y=10,anchor=N)
            self.car_headerplaque = ['Nom plaque','Quantiter_dispo','Quantiter_vendu','plaque cassée']
            self.treeplaque=ttk.Treeview(self.framebtnInventaire,columns=self.car_headerplaque)
            self.treeplaque.place(relx=0.5,rely=0.4,anchor=CENTER)
            cur.execute("SELECT * FROM plaque")
            textplaque=Label(self.framebtnInventaire,text="Plaque",font=("sans serif",15,"bold"),bg="#07033A",fg="#ffffff").place(relx=0.5,rely=0.3,y=-70,anchor=CENTER)
            textplaque=Label(self.framebtnInventaire,text="Tasseaux",font=("sans serif",15,"bold"),bg="#07033A",fg="#ffffff").place(relx=0.5,rely=0.7,y=-70,anchor=CENTER)
            a=cur.fetchall()
            
            self.car_listplaque=[]
            for i in a:
                self.car_listplaque.append((i[0],i[1],i[2],i[3],i[4]))
            for col in self.car_headerplaque:
                self.treeplaque.heading(col, text=col.title(),command=lambda c=col: self.sortby(self.treeplaque, c, 0))
                self.treeplaque.column(col,width=tkFont.Font().measure(col.title()))
            for item in self.car_listplaque:
                self.treeplaque.insert('', 'end',text=item[0],values=item[1:])
                # adjust column's width if necessary to fit each value
                for ix, val in enumerate(item[1:]):
                    col_w = tkFont.Font().measure(val)
                    if self.treeplaque.column(self.car_headerplaque[ix],width=None)<col_w:
                        self.treeplaque.column(self.car_headerplaque[ix], width=col_w)
            self.car_headertasseaux = ['Couleur Tasseaux','Quantiter_dispo','Quantiter_vendu']
            self.treetasseaux=ttk.Treeview(self.framebtnInventaire,columns=self.car_headertasseaux)
            self.treetasseaux.place(relx=0.5,rely=0.8,anchor=CENTER)
            
            cur.execute("SELECT * FROM tasseaux")
            a=cur.fetchall()
             
            self.car_listtasseaux=[]    
            for i in a:
                self.car_listtasseaux.append((i[0],i[1],i[2],i[3]))
            for col in self.car_headertasseaux:
                self.treetasseaux.heading(col, text=col.title(),command=lambda c=col: self.sortby(self.treetasseaux, c, 0))
                self.treetasseaux.column(col,width=tkFont.Font().measure(col.title()))  
            for item in self.car_listtasseaux:
                self.treetasseaux.insert('', 'end',text=item[0],values=item[1:])
                # adjust column's width if necessary to fit each value
                for ix, val in enumerate(item[1:]):
                    col_w = tkFont.Font().measure(val)
                    if self.treetasseaux.column(self.car_headertasseaux[ix],width=None)<col_w:
                        self.treetasseaux.column(self.car_headertasseaux[ix], width=col_w)

        else:
            self.compteur=True
            return self.Inventaire()
    def toplevelplaque(self):
         self.toplevelajtplaque=Toplevel(self.framebtnInventaire,width=1000,height=600,bg='#07033A')
         self.framebtnplaqueparametre=Frame(self.toplevelajtplaque,width=350,height=600,bg="#677ca0")
         self.framebtnplaqueparametre.place(x=0,y=0,anchor=NW)
         self.btnframeajtplaque=Button(self.framebtnplaqueparametre,command=self.ajouterplaque,text="Ajouter Un modele de plaque",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
         self.btnframemodifierplaque=Button(self.framebtnplaqueparametre,command=self.modifierplaque,text="Modifier les information d'une plaque",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
         self.btnframesupplaque=Button(self.framebtnplaqueparametre,command=self.supprimerplaque,text="Supprimer une plaque",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
         self.btnframeajtplaque.place(relx=0.5,y=50,anchor=CENTER)
         self.btnframemodifierplaque.place(relx=0.5,y=100,anchor=CENTER)
         self.btnframesupplaque.place(relx=0.5,y=150,anchor=CENTER)
         self.toplevelajtplaque.mainloop
    def topleveltasseaux(self):
         self.toplevelajttasseaux=Toplevel(self.framebtnInventaire,width=1000,height=600,bg='#07033A')
         self.framebtntasseauxparametre=Frame(self.toplevelajttasseaux,width=350,height=600,bg="#677ca0")
         self.framebtntasseauxparametre.place(x=0,y=0,anchor=NW)
         self.btnframeajttasseaux=Button(self.framebtntasseauxparametre,command=self.ajoutertasseaux,text="Ajouter Un modele de tasseaux",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
         self.btnframemodifiertasseaux=Button(self.framebtntasseauxparametre,command=self.modifiertasseaux,text="Modifier les information d'un tasseaux",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
         self.btnframesuptasseaux=Button(self.framebtntasseauxparametre,command=self.supprimertasseaux,text="Supprimer un tasseaux",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
         self.btnframeajttasseaux.place(relx=0.5,y=50,anchor=CENTER)
         self.btnframemodifiertasseaux.place(relx=0.5,y=100,anchor=CENTER)
         self.btnframesuptasseaux.place(relx=0.5,y=150,anchor=CENTER)
         self.toplevelajttasseaux.mainloop


    def ajouterplaque(self):
         
         self.frameajouterplaque=Frame(self.toplevelajtplaque,width=630,height=580,bg="#677ca0")
         self.frameajouterplaque.place(x=360,y=10,anchor=NW)
         self.btnconfirmerajtplaque=Button(self.frameajouterplaque,text="Confirmer",command=self.confirmer_plaqueajout,font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
         self.btnconfirmerajtplaque.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
         self.nom_plaque=Label(self.frameajouterplaque,text="Numero de la plaque",font=("sans serif",10,"bold"),width=30, height=2,bg='#07033A',fg='#ffffff').place(relx=0.5,y=100,anchor=CENTER)
         self.nom_plaqueentry=Entry(self.frameajouterplaque,width=40)
         self.nom_plaqueentry.place(relx=0.5,y=140,anchor=CENTER)
         self.quantiterdispotext=Label(self.frameajouterplaque,text="Quantiter disponible",font=("sans serif",10,"bold"),width=30, height=2,bg='#07033A',fg='#ffffff').place(relx=0.5,y=200,anchor=CENTER)
         self.quantiterdispo=Entry(self.frameajouterplaque,width=40)
         self.quantiterdispo.place(relx=0.5,y=240,anchor=CENTER)
         self.quantitercassertext=Label(self.frameajouterplaque,text="Quantiter Casser",font=("sans serif",10,"bold"),width=30, height=2,bg='#07033A',fg='#ffffff').place(relx=0.5,y=300,anchor=CENTER)
         self.quantitercasser=Entry(self.frameajouterplaque,width=40)
         self.quantitercasser.place(relx=0.5,y=340,anchor=CENTER)
    def confirmer_plaqueajout(self):
        if self.nom_plaqueentry.get()=="" or self.quantiterdispo=="" :
            messagebox.showerror("Erreur","Veuillez remplir tout les champs et mettre")
        else:
            valeur=(self.nom_plaqueentry.get(),self.quantiterdispo.get(),0,self.quantitercasser.get(),75)
            cur.execute("INSERT INTO plaque (nom_plaque,quantiter_dispo,quantiter_vendu,casser,prix)VALUES(?,?,?,?,?)",(valeur[0],valeur[1],valeur[2],valeur[3],valeur[4]))
            bd.commit()
            messagebox.showinfo("Succes",f"votre plaque {valeur[0]} a été ajouter avec une quantiter de {valeur[1]} et {valeur[2] } plaque cassé")
            self.toplevelajtplaque.destroy()
            self.Inventaire()
    def modifierplaque(self):
         self.framemodifierplaque=Frame(self.toplevelajtplaque,width=630,height=580,bg="#677ca0")
         self.framemodifierplaque.place(x=360,y=10,anchor=NW)
         btn1=Button(self.framemodifierplaque,text="Modifier le Nom ",command=self.modifierplaque_nom,font=("sans serif",10,"bold")).place(x=10,y=10)
         btn2=Button(self.framemodifierplaque,text="Modifier la quantiter ",command=self.modifierplaque_quantiter,font=("sans serif",10,"bold")).place(relx=0.5,x=-10,y=10,anchor=N)
         btn3=Button(self.framemodifierplaque,text="modifier les plaque casser ",command=self.modifierplaque_casser,font=("sans serif",10,"bold")).place(relx=1,x=-10,y=10,anchor=NE)
    def modifierplaque_nom(self):
        cur.execute("SELECT id_plaque,nom_plaque FROM plaque")
        bd.commit()
        lstplaqueid=cur.fetchall()
        self.framemodifierplaque1=Frame(self.framemodifierplaque,width=500,height=400)
        self.framemodifierplaque1.place(relx=0.5,rely=0.5,anchor=CENTER)
        liste_plaque_modif_txt=Label(self.framemodifierplaque1,text="Selectionner votre plaque a modifier",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,y=-60,anchor=CENTER)
        self.liste_plaque_modif=ttk.Combobox(self.framemodifierplaque1,values=lstplaqueid)
        self.liste_plaque_modif.place(relx=0.5,rely=0.4,y=-30,anchor=CENTER)
        textnom=Label(self.framemodifierplaque1,text="Choisir le nouveau nom dee votre plaque",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,anchor=CENTER)
        self.entrynom=Entry(self.framemodifierplaque1)
        self.entrynom.place(relx=0.5,rely=0.5,anchor=CENTER)
        self.btnconfirmermodifierplaque=Button(self.framemodifierplaque,command=self.confirmemodifnom,text="Confirmer",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
        self.btnconfirmermodifierplaque.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
    def confirmemodifnom(self):
        value = (self.liste_plaque_modif.get(),self.entrynom.get())
        
        if value[0] =="" or value[1]=="":
            messagebox.showerror("Erreur","Veuiller remplir tout les information")
        else:
            cur.execute("UPDATE plaque SET nom_plaque = ? WHERE id_plaque=? ",(value[1],value[0].split(" ",1)[0]))
            messagebox.showinfo("Succes","Votre modification a bien été enregistrer")
            self.Inventaire()
            self.toplevelajtplaque.destroy()
    def modifierplaque_quantiter(self):
        cur.execute("SELECT id_plaque,nom_plaque,quantiter_dispo FROM plaque")
        bd.commit()
        lstplaqueid=cur.fetchall()
        self.framemodifierplaque2=Frame(self.framemodifierplaque,width=500,height=400)
        self.framemodifierplaque2.place(relx=0.5,rely=0.5,anchor=CENTER)
        liste_plaque_modif_txt=Label(self.framemodifierplaque2,text="Selectionner votre plaque a modifier",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,y=-60,anchor=CENTER)
        self.liste_plaque_modifquant=ttk.Combobox(self.framemodifierplaque2,values=lstplaqueid)
        self.liste_plaque_modifquant.place(relx=0.5,rely=0.4,y=-30,anchor=CENTER)
        textquantiet=Label(self.framemodifierplaque2,text="choisir la nouvelle qauntiter",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,anchor=CENTER)
        self.entryquantiter=Entry(self.framemodifierplaque2)
        self.entryquantiter.place(relx=0.5,rely=0.5,anchor=CENTER)
        self.btnconfirmermodifierplaque=Button(self.framemodifierplaque,command=self.confirmerquantiterplaque,text="Confirmer",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
        self.btnconfirmermodifierplaque.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
    def confirmerquantiterplaque(self):
        if self.liste_plaque_modifquant.get() == "" or self.entryquantiter.get()=="":
            messagebox.showerror("Erreur","Veuiller remplir tout les information")
        else:
            cur.execute("UPDATE plaque SET quantiter_dispo = ? WHERE id_plaque=?",(self.entryquantiter.get(),(self.liste_plaque_modifquant.get()).split(" ",1)[0]))
            messagebox.showinfo("SUcces","Votre modification a bien été realiser")
            self.framemodifierplaque.destroy()
            self.Inventaire()
    def modifierplaque_casser(self):
        self.framemodifierplaque3=Frame(self.framemodifierplaque,width=500,height=400)
        self.framemodifierplaque3.place(relx=0.5,rely=0.5,anchor=CENTER) 
        cur.execute("SELECT id_plaque,nom_plaque,casser FROM plaque")
        self.choixplaquemodif=cur.fetchall()
        self.textchoix=Label(self.framemodifierplaque3,text="Selectionner votre plaque a modifier",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,y=-60,anchor=CENTER)
        self.liste_plaque_modifcasser=ttk.Combobox(self.framemodifierplaque3,values=self.choixplaquemodif)
        self.liste_plaque_modifcasser.place(relx=0.5,rely=0.4,y=-30,anchor=CENTER)
        textcasser=Label(self.framemodifierplaque3,text="choisir le nombre de plaque casser",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,anchor=CENTER)
        self.entrycasser=Entry(self.framemodifierplaque3)
        self.entrycasser.place(relx=0.5,rely=0.5,anchor=CENTER)
        self.btnconfirmermodifierplaque=Button(self.framemodifierplaque,command=self.confirmercasserplaque,text="Confirmer",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
        self.btnconfirmermodifierplaque.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
    def confirmercasserplaque(self):
        if self.liste_plaque_modifcasser.get() == "" or self.entrycasser.get()=="":
            messagebox.showerror("Erreur","Veuiller remplir tout les information")
        else:
            cur.execute("UPDATE plaque SET casser = ? WHERE id_plaque=?",(self.entrycasser.get(),(self.liste_plaque_modifcasser.get()).split(" ",1)[0]))
            messagebox.showinfo("SUcces","Votre modification a bien été realiser")
            self.framemodifierplaque.destroy()
            self.Inventaire()
    def supprimerplaque(self):
         self.framesupprimerplaque=Frame(self.toplevelajtplaque,width=630,height=580,bg="#677ca0")
         self.framesupprimerplaque.place(x=360,y=10,anchor=NW)
         self.btnconfirmersupplaque=Button(self.framesupprimerplaque,text="Confirmer",command=self.confirmersupprimerplaque,font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
         self.btnconfirmersupplaque.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
         
         cur.execute("SELECT id_plaque,nom_plaque,quantiter_dispo FROM plaque")
         bd.commit()
         lstplaqueid=cur.fetchall()
         text=Label(self.framesupprimerplaque,text="Choisir la plaque a supprimer ",font=("sans sherif",11,"bold")).place(relx=0.5,rely=0.3,y=-25,anchor=CENTER)
         self.plaquesupentry=ttk.Combobox(self.framesupprimerplaque,values=lstplaqueid)
         self.plaquesupentry.place(relx=0.5,rely=0.3,anchor=CENTER)
    def confirmersupprimerplaque(self):
        self.plaquesupentry.get()
        cur.execute("DELETE FROM plaque WHERE id_plaque = ?",((self.plaquesupentry.get()).split(" ",1)[0]))
        messagebox.showinfo("SUcces","votre plaque a bien etais supprimer")
        self.Inventaire()
        self.framemodifierplaque.destroy()
    def ajoutertasseaux(self):
        self.frameajoutertasseaux=Frame(self.toplevelajttasseaux,width=630,height=580,bg="#677ca0")
        self.frameajoutertasseaux.place(x=360,y=10,anchor=NW)
        self.btnconfirmerajttasseaux=Button(self.frameajoutertasseaux,command=self.confirmer_tasseauxajout,text="Confirmer",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
        self.btnconfirmerajttasseaux.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
        self.nom_tasseaux=Label(self.frameajoutertasseaux,text="Nom du tasseaux",font=("sans serif",10,"bold"),width=30, height=2,bg='#07033A',fg='#ffffff').place(relx=0.5,y=100,anchor=CENTER)
        self.nom_tasseauxentry=Entry(self.frameajoutertasseaux,width=40)    
        self.nom_tasseauxentry.place(relx=0.5,y=140,anchor=CENTER)
        self.quantiterdispotext=Label(self.frameajoutertasseaux,text="Quantiter disponible",font=("sans serif",10,"bold"),width=30, height=2,bg='#07033A',fg='#ffffff').place(relx=0.5,y=200,anchor=CENTER)
        self.quantiterdispo=Entry(self.frameajoutertasseaux,width=40)
        self.quantiterdispo.place(relx=0.5,y=240,anchor=CENTER)
        
    def confirmer_tasseauxajout(self):
        if self.nom_tasseauxentry.get()=="" or self.quantiterdispo=="" :
            messagebox.showerror("Erreur","Veuillez remplir tout les champs et mettre")
        else:
            valeur=(self.nom_tasseauxentry.get(),self.quantiterdispo.get(),0,75)
            cur.execute("INSERT INTO tasseaux (couleurTasseaux,quantiter_dispo,quantiter_vendu,prix)VALUES(?,?,?,?)",(valeur[0],valeur[1],valeur[2],valeur[3]))
            bd.commit()
            messagebox.showinfo("Succes",f"votre tasseaux {valeur[0]} a été ajouter avec une quantiter de {valeur[1]} ")
            self.toplevelajttasseaux.destroy()
            self.Inventaire()
    def modifiertasseaux(self):
        self.framemodifiertasseaux=Frame(self.toplevelajttasseaux,width=630,height=580,bg="#677ca0")
        self.framemodifiertasseaux.place(x=360,y=10,anchor=NW)
        btn1=Button(self.framemodifiertasseaux,text="Modifier le Nom ",command=self.modifiertasseaux_nom,font=("sans serif",10,"bold")).place(x=10,y=10)
        btn2=Button(self.framemodifiertasseaux,text="Modifier la quantiter ",command=self.modifiertasseaux_quantiter,font=("sans serif",10,"bold")).place(relx=1,x=-70,y=10,anchor=N) 
        
    def modifiertasseaux_nom(self): 
        cur.execute("SELECT id_tasseaux,couleurTasseaux FROM tasseaux")
        bd.commit()
        lsttasseauxid=cur.fetchall()
        self.framemodifiertasseaux1=Frame(self.framemodifiertasseaux,width=500,height=400)
        self.framemodifiertasseaux1.place(relx=0.5,rely=0.5,anchor=CENTER)
        liste_tasseaux_modif_txt=Label(self.framemodifiertasseaux1,text="Selectionner votre tasseaux a modifier",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,y=-60,anchor=CENTER)
        self.liste_tasseaux_modif=ttk.Combobox(self.framemodifiertasseaux1,values=lsttasseauxid)
        self.liste_tasseaux_modif.place(relx=0.5,rely=0.4,y=-30,anchor=CENTER)
        textnom=Label(self.framemodifiertasseaux1,text="Choisir le nouveau nom de votre tasseaux",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,anchor=CENTER)
        self.entrynom=Entry(self.framemodifiertasseaux1)
        self.entrynom.place(relx=0.5,rely=0.5,anchor=CENTER)
        self.btnconfirmermodifiertasseaux=Button(self.framemodifiertasseaux,command=self.confirmemodifnomtasseaux,text="Confirmer",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
        self.btnconfirmermodifiertasseaux.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
    def confirmemodifnomtasseaux(self):
        value = (self.liste_tasseaux_modif.get(),self.entrynom.get())
        
        if value[0] =="" or value[1]=="":
            messagebox.showerror("Erreur","Veuiller remplir tout les information")
        else:
            cur.execute("UPDATE tasseaux SET couleurTasseaux = ? WHERE id_tasseaux=? ",(value[1],value[0].split(" ",1)[0]))
            messagebox.showinfo("Succes","Votre modification a bien été enregistrer")
            self.Inventaire()
            self.toplevelajttasseaux.destroy()
    def modifiertasseaux_quantiter(self):
        cur.execute("SELECT id_tasseaux,couleurTasseaux,quantiter_dispo FROM tasseaux")
        bd.commit()
        lsttasseauxid=cur.fetchall()
        self.framemodifiertasseaux2=Frame(self.framemodifiertasseaux,width=500,height=400)
        self.framemodifiertasseaux2.place(relx=0.5,rely=0.5,anchor=CENTER)
        liste_tasseaux_modif_txt=Label(self.framemodifiertasseaux2,text="Selectionner votre tasseaux a modifier",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,y=-60,anchor=CENTER)
        self.liste_tasseaux_modifquant=ttk.Combobox(self.framemodifiertasseaux2,values=lsttasseauxid)
        self.liste_tasseaux_modifquant.place(relx=0.5,rely=0.4,y=-30,anchor=CENTER)
        textquantiet=Label(self.framemodifiertasseaux2,text="choisir la nouvelle qauntiter",font=("sans serif",10,"bold")).place(relx=0.5,rely=0.4,anchor=CENTER)
        self.entryquantiter=Entry(self.framemodifiertasseaux2)
        self.entryquantiter.place(relx=0.5,rely=0.5,anchor=CENTER)
        self.btnconfirmermodifiertasseaux=Button(self.framemodifiertasseaux,command=self.confirmerquantitertasseaux,text="Confirmer",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
        self.btnconfirmermodifiertasseaux.place(relx=0.5,rely=1,y=-50,anchor=CENTER)    
    def confirmerquantitertasseaux(self):    
        if self.liste_tasseaux_modifquant.get() == "" or self.entryquantiter.get()=="":
            messagebox.showerror("Erreur","Veuiller remplir tout les information")
        else:
            cur.execute("UPDATE tasseaux SET quantiter_dispo = ? WHERE id_tasseaux=?",(self.entryquantiter.get(),(self.liste_tasseaux_modifquant.get()).split(" ",1)[0]))
            messagebox.showinfo("SUcces","Votre modification a bien été realiser")
            self.framemodifiertasseaux.destroy()
            self.Inventaire()
    
    def supprimertasseaux(self):
        self.framesupprimertasseaux=Frame(self.toplevelajttasseaux,width=630,height=580,bg="#677ca0")
        self.framesupprimertasseaux.place(x=360,y=10,anchor=NW)
        self.btnconfirmersuptasseaux=Button(self.framesupprimertasseaux,command=self.confirmersupprimertasseaux,text="Confirmer",font=("sans serif",10,"bold"),width=40, height=2,bg='#1ea24b',fg='#ffffff')
        self.btnconfirmersuptasseaux.place(relx=0.5,rely=1,y=-50,anchor=CENTER)
        cur.execute("SELECT id_tasseaux,couleurTasseaux FROM tasseaux")
        bd.commit()
        lsttasseauxid=cur.fetchall()
        text=Label(self.framesupprimertasseaux,text="Choisir le tasseaux a supprimer ",font=("sans sherif",11,"bold")).place(relx=0.5,rely=0.3,y=-25,anchor=CENTER)
        self.tasseauxsupentry=ttk.Combobox(self.framesupprimertasseaux,values=lsttasseauxid)
        self.tasseauxsupentry.place(relx=0.5,rely=0.3,anchor=CENTER)
    def confirmersupprimertasseaux(self):
        self.tasseauxsupentry.get()
        cur.execute("DELETE FROM tasseaux WHERE id_tasseaux = ?",((self.tasseauxsupentry.get()).split(" ",1)[0]))
        messagebox.showinfo("SUcces","votre tasseaux a bien etais supprimer")
        self.Inventaire()
        self.framemodifiertasseaux.destroy()





    def ajouter_vente(self):
                self.frameajouter_vente=Frame(self.framebtnAccueil,width=1000,height=int(self.screen_height)-290,bg='#07033A')
                self.frameajouter_vente.place(relx=0.5,rely=0.6,anchor=CENTER)
                self.btnajoutervente.config(bg='#07033A',fg='#ffffff')
                self.btnajouterinstallation.config(bg='#ffffff',fg='#000000')
                self.btnajouterlivraison.config(bg='#ffffff',fg='#000000')
                self.labelnom=Label(self.frameajouter_vente,text='Nom :',bg='#ffffff')
                self.labelnom.place(relx=0.25,rely=0.26)
                self.nomentry=Entry(self.frameajouter_vente,bg='#ffffff')
                self.nomentry.place(relx=0.25,rely=0.30)
                self.numeroentry=Entry(self.frameajouter_vente,bg='#ffffff')
                self.numeroentry.place(relx=0.25,rely=0.3,y=50)
                self.labelnumero=Label(self.frameajouter_vente,text='Numero :',bg='#ffffff')
                self.labelnumero.place(relx=0.25,rely=0.3,y=25)
                self.labeladresse=Label(self.frameajouter_vente,text='Ville :',bg='#ffffff')
                self.labeladresse.place(relx=0.25,rely=0.3,y=75)
                self.adressentry=Entry(self.frameajouter_vente,bg='#ffffff')
                self.adressentry.place(relx=0.25,rely=0.3,y=100)
                cur.execute("SELECT id_plaque , nom_plaque FROM plaque")
                self.idplaquerecup=cur.fetchall()
                cur.execute("SELECT id_tasseaux, couleurTasseaux FROM tasseaux")
                self.tasseauxrecup=cur.fetchall()
                self.numeroplaque=ttk.Combobox(self.frameajouter_vente,values=(self.idplaquerecup))
                self.numeroplaque.place(relx=0.25,rely=0.3,y=150)
                self.labelnumeroplaque=Label(self.frameajouter_vente,text='Numero de plaque',bg='#ffffff')
                self.labelnumeroplaque.place(relx=0.25,rely=0.3,y=125)
                self.quantiterplaque=Entry(self.frameajouter_vente)
                self.quantiterplaque.place(relx=0.25,rely=0.3,y=200)
                self.labelquantiterplaque=Label(self.frameajouter_vente,text='quantiter plaque :',bg='#ffffff')
                self.labelquantiterplaque.place(relx=0.25,rely=0.3,y=175)
                self.entrytasseaux=ttk.Combobox(self.frameajouter_vente,values=self.tasseauxrecup)
                self.entrytasseaux.place(relx=0.6,rely=0.3)
                self.labeltasseaux=Label(self.frameajouter_vente,text='Couleur Tasseaux :',bg='#ffffff')
                self.labeltasseaux.place(relx=0.6,rely=0.3,y=-25)
                self.entrytasseauxquantiter=Entry(self.frameajouter_vente)
                self.entrytasseauxquantiter.place(relx=0.6,rely=0.3,y=50)
                self.labeltasseauxquantiter=Label(self.frameajouter_vente,text='Quantiter Tasseaux :',bg='#ffffff')
                self.labeltasseauxquantiter.place(relx=0.6,rely=0.3,y=25)
                self.date=DateEntry(self.frameajouter_vente, width=12, background='darkblue',foreground='white', borderwidth=2, year=2024,locale='en_US', date_pattern='dd/MM/yyyy')
                self.date.place(relx=0.6,rely=0.3,y=100)
                self.datelabel=Label(self.frameajouter_vente,text='Date :',bg='#ffffff')
                self.datelabel.place(relx=0.6,rely=0.3,y=75)
                self.prixtotal=Entry(self.frameajouter_vente)
                self.prixtotal.place(relx=0.6,rely=0.3,y=150)
                self.prixtotallabel=Label(self.frameajouter_vente,text='Prix Total :',bg='#ffffff')
                self.prixtotallabel.place(relx=0.6,rely=0.3,y=125)
                self.btnconfirmevente=Button(self.frameajouter_vente,text='Confirmer la Vente ',font=("sans serif",15,"bold"),width=20, height=2,bg='#1ea24b',fg='#ffffff',command=self.btnconfirmervente)
                self.btnconfirmevente.place(relx=0.5,rely=0.9,anchor=CENTER)
    def soustraire_quantite(self, plaque_id, quantite_vendue, type_produit="plaque"):
        """Soustrait la quantité vendue de l'inventaire."""
        try:
            # Déterminer la table et la colonne en fonction du type de produit
            if type_produit == "plaque":
                table = "plaque"
                colonne_quantite = "quantiter_dispo"
            elif type_produit == "tasseaux":
                table = "tasseaux"
                colonne_quantite = "quantiter_dispo"
            else:
                messagebox.showerror("Erreur", "Type de produit inconnu.")
                return

            # Récupérer la quantité actuelle du produit
            cur.execute(f"SELECT {colonne_quantite} FROM {table} WHERE id_{type_produit}=?", (plaque_id,))
            quantite_actuelle = cur.fetchone()[0]
            cur.execute(f"SELECT quantiter_vendu FROM {table} WHERE id_{type_produit}=?", (plaque_id,))
            quantiterr_vendu=cur.fetchone()[0]
            
            # Calculer la nouvelle quantité
            nouvelle_quantite = int(quantite_actuelle) - int(quantite_vendue)
            quantiter_vente_total=int(quantiterr_vendu)+int(quantite_vendue)
            if nouvelle_quantite < 0:
                messagebox.showerror("Erreur", "Quantité vendue dépasse la quantité disponible.")
                return
            # Mettre à jour la base de données avec la nouvelle quantité
            cur.execute(f"UPDATE {table} SET {colonne_quantite}=? WHERE id_{type_produit}=?", (nouvelle_quantite, plaque_id))
            cur.execute(f"UPDATE {table} SET quantiter_vendu=? WHERE id_{type_produit}=?", (quantiter_vente_total, plaque_id))
            bd.commit()

            messagebox.showinfo("Succès", "La quantité a été mise à jour avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur s'est produite : {e}")
    def ajouter_installation(self):
                self.btnajoutervente.config(bg='#ffffff',fg='#000000')
                self.btnajouterinstallation.config(bg='#07033A',fg='#ffffff')
                self.btnajouterlivraison.config(bg='#ffffff',fg='#000000')
                # Frame pour le calendrier
                self.Toplevelreservation=Toplevel(self.framebtnAccueil)
                self.calendar = ReservationCalendar(self.Toplevelreservation)

                # Ajouter le calendrier
                
    def ajouter_livraison(self):
                self.frameajouter_livraison=Frame(self.framebtnAccueil,width=1000,height=int(self.screen_height)-290,bg='#07033A')
                self.frameajouter_livraison.place(relx=0.5,rely=0.6,anchor=CENTER)
                self.labelajouterlivrasion=Label(self.frameajouter_livraison,text="Ajouter une vente comme livraison",font=("sans serif",15,"bold")).place(relx=0.5,y=50,anchor=CENTER)
                self.labelajouterlivrasioneee=Label(self.frameajouter_livraison,text="Selectionner la vente a livrais :",font=("sans serif",13,"bold")).place(relx=0.3,rely=0.5,y=-50,anchor=W)
                self.btnajoutervente.config(bg='#ffffff',fg='#000000')
                self.btnajouterinstallation.config(bg='#ffffff',fg='#000000')
                self.btnajouterlivraison.config(bg='#07033A',fg='#ffffff')
                self.textdatelivraison=Label(self.frameajouter_livraison,text="Date de livraison",font=("sans serif",13,"bold")).place(relx=0.3,rely=0.58,y=-30,anchor=W)
                self.entrydatelivraison=DateEntry(self.frameajouter_livraison, width=12, background='darkblue',foreground='white', borderwidth=2, year=2024,locale='en_US', date_pattern='dd/MM/yyyy')
                self.entrydatelivraison.place(relx=0.3,rely=0.57,anchor=NW)
                self.buttonsajtlivraison=Button(self.frameajouter_livraison,command=self.confirmerajtlivraison,text="Confirmer la Livraison",font=("sans serif",15,"bold"),bg="#444444",fg="#ffffff")
                self.buttonsajtlivraison.place(relx=0.5,rely=0.9,anchor=CENTER)
                self.entryadresselivraison=Label(self.frameajouter_livraison,text="Adresse de livraison :",font=("sans serif",13,"bold"))
                self.entryadresselivraison.place(relx=0.3,rely=0.57,y=45,anchor=W)
                self.entryadresselivraison=Entry(self.frameajouter_livraison)
                self.entryadresselivraison.place(relx=0.3,rely=0.58,y=75,anchor=W)
                self.selectionlivraison=[]
                cur.execute('SELECT * FROM historique_vente INNER JOIN client ON client.idclient = historique_vente.idclient')
                bd.commit()
                self.listeventenv=cur.fetchall()
                for y in self.listeventenv:
                    self.selectionlivraison.append((str(y[0]),str(y[9]),str(y[10]),str(y[11]),str(y[4])))
                self.comboxajtlivraison=ttk.Combobox(self.frameajouter_livraison,values=self.selectionlivraison,width=50)
                self.comboxajtlivraison.place(relx=0.3,rely=0.45,y=10,anchor=W)
    def btnconfirmervente(self):
            self.info= (self.nomentry.get(),self.numeroentry.get(),self.adressentry.get(),self.numeroplaque.get(),self.entrytasseaux.get(),self.date.get(),self.entrytasseauxquantiter.get(),self.quantiterplaque.get(),self.prixtotal.get())
            if self.nomentry.get()=="" or self.numeroentry.get()=="" or self.adressentry.get()=="" or self.numeroplaque.get()=="" or self.entrytasseaux.get()=="" or self.date.get() =="" or self.entrytasseauxquantiter.get()=="" or self.quantiterplaque.get()=="" or self.prixtotal.get()=="" :
                messagebox.showerror("erreur","vous devais remplir tout les champs")
            else:    
                cur.execute('SELECT idclient FROM client WHERE nom=? AND numero=?',(self.info[0],self.info[1]))
                bd.commit()
                self.infoclient= cur.fetchall()
                if self.infoclient==[]:
                    cur.execute('INSERT INTO client(nom,numero,mail) VALUES(?,?,?)', (self.info[0], self.info[1], self.info[2]))
                    bd.commit()
                    cur.execute('SELECT idclient FROM client WHERE nom=? AND numero=?',(self.info[0],self.info[1]))
                    bd.commit()
                    self.infoclientnouveau= cur.fetchall()
                    cur.execute('INSERT INTO historique_vente(idclient ,id_plaque ,couleurTasseaux ,date ,quantiter_tasseaux ,quantiter_plaque ,prix_total) VALUES(?,?,?,?,?,?,?)', (self.infoclientnouveau[0][0], self.info[3], self.info[4],self.info[5],self.info[6],self.info[7],self.info[8]))
                    bd.commit()
                    messagebox.showinfo("Info", "Votre vente a bien été enregistrer")
                else:
                    cur.execute('INSERT INTO historique_vente(idclient ,id_plaque ,couleurTasseaux ,date ,quantiter_tasseaux ,quantiter_plaque ,prix_total) VALUES(?,?,?,?,?,?,?)', (self.infoclient[0][0], self.info[3], self.info[4],self.info[5],self.info[6],self.info[7],self.info[8]))
                    bd.commit()
                    messagebox.showinfo("Info", "Votre vente a bien été enregistrer")
                self.soustraire_quantite(self.info[3].split(" ",1)[0], self.info[7], type_produit="plaque")
                self.soustraire_quantite(self.info[4].split(" ",1)[0], self.info[6], type_produit="tasseaux")    
            

    def supvente(self):
        self.toplebelsupvente=Toplevel(self.framehistoriquevente,width=800,height=500)
        self.framesupvente=Frame(self.toplebelsupvente,width=780,height=480,bg="#07033A").place(rely=0.5,relx=0.5,anchor=CENTER)
        self.textsupvente=Label(self.toplebelsupvente,text="Supprimer une Vente",bg="#444444",fg="#ffffff",font=("sans serif",15,"bold")).place(relx=0.5,y=30,anchor=CENTER)
        self.buttonsupvente=Button(self.toplebelsupvente,command=self.confimersuppresion,text="Confirmer la suppresion",font=("sans serif",15,"bold"),bg="#444444",fg="#ffffff").place(relx=0.5,rely=1,y=-50,anchor=CENTER)
        self.supselection=[]
        for y in self.listevente:
            self.supselection.append((str(y[0]),str(y[9]),str(y[10]),str(y[11]),str(y[4])))
        self.comboxsupvente=ttk.Combobox(self.toplebelsupvente,values=self.supselection,width=50)
        self.comboxsupvente.place(relx=0.5,rely=0.5,anchor=CENTER)

        self.toplebelsupvente.mainloop

        
    def confimersuppresion(self):
        self.recup = self.comboxsupvente.get()
        test = self.recup.split(" ", 1)[0]
        
        # Récupérer les informations de la vente à supprimer
        cur.execute("SELECT id_plaque, quantiter_plaque FROM historique_vente WHERE id_vente=?", (test,))
        quantiterplaque = cur.fetchall()
        cur.execute("SELECT quantiter_dispo, quantiter_vendu FROM plaque WHERE id_plaque=?", (quantiterplaque[0][0].split(" ",1)[0],))
        quantiterplaque_init = cur.fetchall()
        bd.commit()
        
        # Calculer les nouvelles quantités
        quantiterajout = int(quantiterplaque[0][1]) + int(quantiterplaque_init[0][0])
        quantitervendu = int(quantiterplaque_init[0][1]) - int(quantiterplaque[0][1])

        # Mettre à jour les quantités dans la base de données
        cur.execute("UPDATE plaque SET quantiter_dispo = ?, quantiter_vendu = ? WHERE id_plaque=?", (quantiterajout, quantitervendu, quantiterplaque[0][0].split(" ",1)[0],))
        bd.commit()
        
        cur.execute("SELECT couleurTasseaux, quantiter_tasseaux FROM historique_vente WHERE id_vente=?", (test,))
        quantitertasseaux = cur.fetchall()
        
        cur.execute("SELECT quantiter_dispo, quantiter_vendu FROM tasseaux WHERE id_tasseaux=?", (quantitertasseaux[0][0].split(" ",1)[0],))
        quantitertasseaux_init = cur.fetchall()
        bd.commit()

        # Calculer les nouvelles quantités
        quantiterajout = int(quantitertasseaux[0][1]) + int(quantitertasseaux_init[0][0])
        quantitervendu = int(quantitertasseaux_init[0][1]) - int(quantitertasseaux[0][1])

        # Mettre à jour les quantités dans la base de données
        cur.execute("UPDATE tasseaux SET quantiter_dispo = ?, quantiter_vendu = ? WHERE id_tasseaux=?", (quantiterajout, quantitervendu, quantitertasseaux[0][0].split(" ",1)[0],))
        bd.commit()

        # Supprimer la vente de l'historique
        cur.execute("DELETE FROM historique_vente WHERE id_vente=?", (test,))
        bd.commit()
        
        # Mettre à jour l'interface utilisateur
        self.framehistoriquevente.place_forget()
        self.framehistoriquevente.place(y=(int(self.screen_height) - 220) / 1.5, relx=0.5, anchor=CENTER)
        
        messagebox.showinfo("Succès", "La vente a été supprimée et les quantités ont été mises à jour avec succès.")
        
        # ...existing code...self.recup=self.comboxsupvente.get()
        test=self.recup.split(" ",1)[0]
        self.toplebelsupvente.destroy()
        self.Historique()
        

    def sortby(self,tree, col, descending):
        """sort tree contents when a column header is clicked on"""
        # grab values to sort
        data = [(tree.set(child, col), child) \
            for child in self.tree.get_children('')]
        # if the data to be sorted is numeric change to float
        #data =  change_numeric(data)
        # now sort the data in place
        data.sort(reverse=descending)
        for ix, item in enumerate(data):
            self.tree.move(item[1], '', ix)
        # switch the heading so it will sort in the opposite direction
        self.tree.heading(col, command=lambda col=col: self.sortby(tree, col, \
            int(not descending)))



    def confirmerajtlivraison(self):
        self.recuplivraison=(self.entrydatelivraison.get(),self.entryadresselivraison.get())
        self.idventelivraison=self.comboxajtlivraison.get() 
        if self.entrydatelivraison.get()=="" or self.entryadresselivraison.get()=="":
            messagebox.showerror("erreur","vous devais remplir tout les champs")
        else:
            cur.execute("SELECT idclient FROM historique_vente WHERE id_vente= ?",(self.idventelivraison.split(" ",1)[0],))
            idlivraisonclient=cur.fetchone()
            bd.commit()
            cur.execute("INSERT INTO livraison(idclient ,date_livraison ,adresse ,id_vente)VALUES(?,?,?,?)",(idlivraisonclient[0],self.recuplivraison[0],self.recuplivraison[1],self.idventelivraison.split(" ",1)[0]))
            bd.commit()
            messagebox.showinfo("Reussi","vous venez d'ajouter une livraison")
        self.Livraison()
    def suplivraison(self):
        self.toplebelsuplivraison=Toplevel(self.framebtnLivraison,width=800,height=500)
        self.framesupvente=Frame(self.toplebelsuplivraison,width=780,height=480,bg="#07033A").place(rely=0.5,relx=0.5,anchor=CENTER)
        self.textsuplivraison=Label(self.toplebelsuplivraison,text="Supprimer une Livraison",bg="#444444",fg="#ffffff",font=("sans serif",15,"bold")).place(relx=0.5,y=30,anchor=CENTER)
        self.buttonsuplivraison=Button(self.toplebelsuplivraison,command=self.confimersuppresionlivraison,text="Confirmer la suppresion",font=("sans serif",15,"bold"),bg="#444444",fg="#ffffff").place(relx=0.5,rely=1,y=-50,anchor=CENTER)
        self.supselection=[]
        for y in self.livraisonliste:
            self.supselection.append(y)
        self.comboxsuplivraison=ttk.Combobox(self.toplebelsuplivraison,values=self.supselection,width=50)
        self.comboxsuplivraison.place(relx=0.5,rely=0.5,anchor=CENTER)
        self.toplebelsuplivraison.mainloop
    def confimersuppresionlivraison(self):
        self.recupsuplivraison=self.comboxsuplivraison.get()
        test=self.recupsuplivraison.split(" ",1)[0]
        cur.execute("DELETE FROM livraison WHERE id_vente=? ",(test,))
        bd.commit()
        messagebox.showinfo("info", "Suppresion effectuer!")
        self.toplebelsuplivraison.destroy()
        self.Livraison()
    # Dans votre classe principale



class ScrollableFrame(ttk.Frame):
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        
        canvas = Canvas(self,bg="#000000",width=1200,height=600)
        scrollbar = Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scrollable_frame = Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

class DatabaseManager:
    def __init__(self, db_name="reservations.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        """Crée la table des réservations si elle n'existe pas."""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                date TEXT PRIMARY KEY,
                price REAL,
                wall_type TEXT,
                city TEXT,
                description TEXT
            )
        """)
        self.conn.commit()

    def fetch_reservations(self):
        """Récupère toutes les réservations."""
        self.cursor.execute("SELECT * FROM reservations")
        return {row[0]: {"price": row[1], "wall_type": row[2], "city": row[3], "description": row[4]} for row in self.cursor.fetchall()}

    def save_reservation(self, date, price, wall_type, city, description):
        """Enregistre ou met à jour une réservation."""
        self.cursor.execute("""
            REPLACE INTO reservations (date, price, wall_type, city, description)
            VALUES (?, ?, ?, ?, ?)
        """, (date, price, wall_type, city, description))
        self.conn.commit()

    def delete_reservation(self, date):
        """Supprime une réservation."""
        self.cursor.execute("DELETE FROM reservations WHERE date = ?", (date,))
        self.conn.commit()

    def close(self):
        """Ferme la connexion à la base de données."""
        self.conn.close()




# Create an instance of the App class
fenetre = App()
fenetre.mainloop()
