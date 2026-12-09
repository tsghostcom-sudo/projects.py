import xml.etree.ElementTree as ET
import sys
from tkinter import *
from tkinter import ttk

types=["ordinateur", "serveur", "routeur", "imprimante"]
etats=["actif", "inactif", "maintenance"]
lists=[]
tree=ET.parse("equipements.xml")  #lire xml fichier
root=tree.getroot() #root = equipements

mdp="admin123" #le mot de passe
acces=False #devient True si le mot de passe est correct

#couleurs de l'application
fond="#EDF1F8"
bleu="#0F2A52"
accent="#1E4D8C"
texte="#0F1B2D"

def couleurs(fen): #applique les couleurs à une fenêtre et à tous ses widgets
    fen.config(bg=fond)
    fen.option_add("*Frame.background",fond)
    fen.option_add("*Label.background",fond)
    fen.option_add("*Label.foreground",texte)
    fen.option_add("*Button.background",accent)
    fen.option_add("*Button.foreground","white")
    fen.option_add("*Button.activeBackground",bleu)
    fen.option_add("*Button.activeForeground","white")
    fen.option_add("*Button.relief","flat")
    fen.option_add("*Spinbox.readonlyBackground","white")

def readlist(): #lit le xml et remplit la liste lists (un équipement = une liste de 6 valeurs)
    lists.clear()
    for device in root:
        lists.append([device.get("id"),#[0]
                      device.findtext("nom"),#[1]
                      device.findtext("ip"),
                      device.findtext("type"),
                      device.findtext("date_installation"),
                      device.findtext("etat")])
readlist()

def afficher(liste): #vide le tableau puis affiche la liste donnée (utilisée par toutes les fonctions)
    for row in table.get_children():
        table.delete(row)
    table.heading("nom",text="Nom") #remet les titres normaux (stat les change)
    table.heading("ip",text="IP")
    for item in liste:
        table.insert("","end", values=item)

def tout(): #affiche tous les équipements
    afficher(lists)

def inactif(): #affiche seulement les équipements inactifs
    resultat=[]
    for item in lists:
        if item[5]=="inactif":
            resultat.append(item)
    afficher(resultat)

def cherchertype(): #affiche les équipements du type choisi dans la liste
    resultat=[]
    for item in lists:
        if item[3]==text2.get():
            resultat.append(item)
    afficher(resultat)

def chercherid(): #cherche un équipement par son id (vérifie que c'est un nombre)
    resultat=[]
    if not text1.get().isdigit():
        resultat=[["","le id","doit etre","un nombre","",""]]
    else:
        for item in lists:
            if item[0]==text1.get():
                resultat.append(item)
        if len(resultat)==0:
            resultat=[["","aucun","équipement","trouvé","",""]]
    afficher(resultat)

def stat(): #affiche les statistiques : total, nombre par type, actifs, ip différentes
    actifs=0
    ips=set() #un set garde seulement les ip différentes
    resultat=[["","total",len(lists),"","",""]]
    for t in types:
        n=0
        for item in lists:
            if item[3]==t:
                n+=1
        resultat.append(["",t,n,"","",""])
    for item in lists:
        if item[5]=="actif":
            actifs+=1
        ips.add(item[2])
    resultat.append(["","actifs",actifs,"","",""])
    resultat.append(["","ip différentes",len(ips),"","",""])
    afficher(resultat)
    table.heading("nom",text="statistique") #titres propres à la stat
    table.heading("ip",text="valeur")

def modifier(): #change l'état de la ligne choisie dans le tableau
    selection=table.selection() #la ligne choisie dans le tableau
    if len(selection)==0:
        info.config(text="choisissez d'abord une ligne dans le tableau")
        return
    id_eq=str(table.item(selection[0])["values"][0])
    trouve=False
    for item in lists:
        if item[0]==id_eq:
            item[5]=text3.get()
            trouve=True
    if trouve==False: #ligne de stat ou de message
        info.config(text="cette ligne n'est pas un équipement")
        return
    afficher(lists)
    info.config(text="état de l'équipement "+id_eq+" modifié (pensez à sauvegarder)")

def ajouter(): #vérifie les champs (ip et date) puis ajoute un nouvel équipement
    nom=text4.get().strip()
    ip=text5.get().strip()
    date=text7.get().strip()
    if nom=="" or ip=="" or date=="":
        info.config(text="remplissez tous les champs")
        return
    parties=ip.split(".")
    ipok=len(parties)==4
    for p in parties:
        if not p.isdigit() or int(p)>255:
            ipok=False
    if ipok==False:
        info.config(text="adresse ip invalide (exemple : 192.168.10.5)")
        return
    if len(date)!=10 or date[4]!="-" or date[7]!="-":
        info.config(text="date invalide (format aaaa-mm-jj)")
        return
    lists.append([str(len(lists)+1),nom,ip,text6.get(),date,"actif"]) #nouvel id = nombre d'équipements + 1
    text4.delete(0,END)
    text5.delete(0,END)
    text7.delete(0,END)
    afficher(lists)
    info.config(text="équipement ajouté (pensez à sauvegarder)")

def sauvegarder(): #écrit la liste dans le fichier equipements.xml
    apps=ET.Element("equipements")
    for item in lists:
        appareil=ET.SubElement(apps,"equipement")
        appareil.set("id",item[0])
        ET.SubElement(appareil,"nom").text=item[1]
        ET.SubElement(appareil,"ip").text=item[2]
        ET.SubElement(appareil,"type").text=item[3]
        ET.SubElement(appareil,"date_installation").text=item[4]
        ET.SubElement(appareil,"etat").text=item[5]
    arbre=ET.ElementTree(apps)
    ET.indent(arbre,space=" ")
    arbre.write("equipements.xml",encoding="utf-8")
    info.config(text="modifications enregistrées dans equipements.xml")

def quitter(): #ferme la fenêtre principale
    window.destroy()


#---------- fenêtre de connexion (mot de passe) ----------
def valider(event=None): #vérifie le mot de passe : correct = ouvre l'application, faux = message d'erreur
    global acces
    if textmdp.get()==mdp:
        acces=True
        loginwin.destroy() #ferme la fenêtre de connexion
    else:
        labelerr.config(text="mot de passe incorrect")
        textmdp.delete(0,END)

loginwin=Tk()
couleurs(loginwin)
loginwin.title("connexion")
loginwin.geometry("300x160")

labelmdp=Label(loginwin,text="entrez le mot de passe :")
labelmdp.pack(pady=(15,5))

textmdp=Entry(loginwin,show="*") #show="*" cache les caractères tapés
textmdp.pack()
textmdp.focus()

buttonmdp=Button(loginwin,text="valider",command=valider)
buttonmdp.pack(pady=5)

labelerr=Label(loginwin,text="",fg="red")
labelerr.pack()

loginwin.bind("<Return>",valider) #la touche Entrée valide aussi
loginwin.mainloop()

if acces==False: #fenêtre fermée sans bon mot de passe : le programme s'arrête
    sys.exit()


window= Tk()# creation de la fenetre
couleurs(window)
window.title("gestion des équipements d'un réseau")
window.geometry("1200x600")
window.columnconfigure(0,weight=1,uniform="group1")
window.columnconfigure(1,weight=1,uniform="group1")#pour que le frame1 et frame2 ont le meme surface
window.rowconfigure(0,weight=1)

frame1=Frame(window)
frame1.grid(column=0,row=0,sticky="nsew")

frame1.columnconfigure(0,weight=1)
frame1.columnconfigure(1,weight=0)

label1=Label(frame1,text="rechercher un équipement par son identifiant :")
label1.grid(column=0,row=0,sticky="w")

text1=Entry(frame1)
text1.grid(column=0,row=1,sticky="ew")

idbutton=Button(frame1,text="rechercher",command=chercherid)
idbutton.grid(column=1,row=1)

label2=Label(frame1,text="rechercher les équipements par type :")
label2.grid(column=0,row=2,sticky="w")

text2= Spinbox(frame1, values=types, state="readonly")
text2.grid(column=0,row=3,sticky="ew")

typebutton=Button(frame1,text="rechercher",command=cherchertype)
typebutton.grid(column=1,row=3)

affichertout=Button(frame1,text="afficher tout",command=tout)
affichertout.grid(column=0,row=4,sticky="ew")

afficherinactif=Button(frame1,text="afficher inactif",command=inactif)
afficherinactif.grid(column=0,row=5,sticky="ew")

afficherstat=Button(frame1,text="afficher statistique",command=stat)
afficherstat.grid(column=0,row=6,sticky="ew")

sauvgarderb=Button(frame1,text="sauvegarder",command=sauvegarder)
sauvgarderb.grid(column=0,row=7,sticky="ew")

quiterb=Button(frame1,text="quitter",command=quitter)
quiterb.grid(column=0,row=8,sticky="ew")

frame2=Frame(window)
frame2.grid(column=1,row=0,sticky="nsew")

frame2.columnconfigure(0,weight=1)
frame2.rowconfigure(0,weight=1)

style=ttk.Style() #style du tableau
style.theme_use("clam")
style.configure("Treeview",background="white",fieldbackground="white",foreground=texte,rowheight=26)
style.configure("Treeview.Heading",background=bleu,foreground="white",font=("Arial",10,"bold"))
style.map("Treeview",background=[("selected",accent)],foreground=[("selected","white")])
style.map("Treeview.Heading",background=[("active",accent)])

table=ttk.Treeview(frame2, columns=("id","nom","ip","type","date","etat",),show="headings")
table.grid(column=0,row=0,sticky="nsew")

table.heading("id",text="ID")
table.heading("nom",text="Nom")
table.heading("ip",text="IP")
table.heading("type",text="Type")
table.heading("date",text="Date installation")
table.heading("etat",text="Etat")

table.column("id",width=40,minwidth=20,stretch=True,anchor="center")
table.column("nom",width=120,minwidth=30,stretch=True,anchor="center")
table.column("ip",width=80,minwidth=30,stretch=True,anchor="center")
table.column("type",width=80,minwidth=30,stretch=True,anchor="center")
table.column("date",width=100,minwidth=40,stretch=True,anchor="center")
table.column("etat",width=60,minwidth=25,stretch=True,anchor="center")

#sous le tableau : modifier, ajouter et les messages
frame3=Frame(frame2)
frame3.grid(column=0,row=1,sticky="ew",pady=10)
for c in range(4):
    frame3.columnconfigure(c,weight=1)

label3=Label(frame3,text="modifier l'état de la ligne choisie dans le tableau :")
label3.grid(column=0,row=0,columnspan=4,sticky="w")

text3=Spinbox(frame3,values=etats,state="readonly")
text3.grid(column=0,row=1,columnspan=4,sticky="ew")

modifierb=Button(frame3,text="modifier",command=modifier)
modifierb.grid(column=4,row=1)

label4=Label(frame3,text="ajouter un équipement :")
label4.grid(column=0,row=2,columnspan=5,sticky="w",pady=(10,0))

label5=Label(frame3,text="nom")
label5.grid(column=0,row=3,sticky="w")
label6=Label(frame3,text="adresse ip")
label6.grid(column=1,row=3,sticky="w")
label7=Label(frame3,text="type")
label7.grid(column=2,row=3,sticky="w")
label8=Label(frame3,text="date (aaaa-mm-jj)")
label8.grid(column=3,row=3,sticky="w")

text4=Entry(frame3)
text4.grid(column=0,row=4,sticky="ew")
text5=Entry(frame3)
text5.grid(column=1,row=4,sticky="ew")
text6=Spinbox(frame3,values=types,state="readonly")
text6.grid(column=2,row=4,sticky="ew")
text7=Entry(frame3)
text7.grid(column=3,row=4,sticky="ew")

ajouterb=Button(frame3,text="ajouter",command=ajouter)
ajouterb.grid(column=4,row=4)

info=Label(frame3,text="")
info.grid(column=0,row=5,columnspan=5,sticky="w",pady=(10,0))

tout() #affiche les équipements au démarrage

window.mainloop()

