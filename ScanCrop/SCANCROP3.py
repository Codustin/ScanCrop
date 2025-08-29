import os
import json
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from PIL import Image, ImageTk, ImageDraw
import numpy as np  
import csv
import shutil
import time
import matplotlib.pyplot as plt
import pandas as pd
import tkinter.ttk as ttk
try:
    from idlelib.tooltip import Hovertip
except ImportError:
    Hovertip = None

class ImageViewerApp:

# General class for the image viewer application

    def __init__(self, file_root):
        self.image_references = []  # For garbage collection prevention
        self.tk_img = None
        self.root = file_root
        self.root.title("Image Viewer with Rectangle Selection")
        self.parameters = {
            "plant_species": {"Canal1": "Red"},
            "item": {"Canal2": "Green"},
            "colorimetry": {"Canal3": "Blue"}
        }
    # Variables

        #Handling image pairs
        self.paired_files = []  # List of triplets of file paths (one from each directory)
        self.directory_paths = {}  # To store paths of the three directories
        self.current_image_index = 0 # Index of the current image in paired_files
        self.current_directory = None  # Key for the current directory in directory_paths
        
        # Rectangle selection attributes
        self.rect_start = None  # to store the coordinates of the first point of the rectangle
        self.rect_end = None  # to store the coordinates of the first point of the rectangle
        self.rect_id = None  #  to store the coordinates of the rectangle
        self.selection_rect = None  # To store the current selection rectangle coordinates

        # Classes management 
        self.classes_of_interest = {}  # To store groups of classes of interest defined by the user
        self.classes_values_of_interest = []  # To store values of classes of interest defined by the user

        # CSV building attributes
        self.class_columns = []  # To store class columns for the CSV file
        self.heights_columns = []  # To store columns for heights in the CSV file
        self.class_heights_columns = []  # To store class heights columns for the CSV file
        
        # To manage display of class names legend and visualisation images
        self.legend_items = []  # List to store legend elements
        self.vis_image_id = None # ID of the class visualization image on the canvas
        self.vis_tk_img = None # To store the PhotoImage of the class visualization image
       

        # Polygon selection attributes
        self.polygon_points = []        # Stores points of the polygon being drawn
        self.polygon_id = None          # Canvas ID of the polygon being drawn
        self.is_drawing_polygon = False # Flag indicating polygon selection mode
        self.polygon_sel = None         # Stores completed polygon coordinates
        self.polygon_marker_ids = []  # Canvas IDs for the draggable markers
        self.dragging_marker_idx = None  # Index of the marker being dragged
        self.is_marker_dragging = False # Flag to indicate if a marker is being dragged

          # Language support
        self.languages = {
            "en": {
                "load_directories": "Load Directories",
                "load_reference": "Load Reference",
                "set_reference": "Set Reference",
                "group_species": "Group Species",
                "go": "Go",
                "previous": "Previous",
                "next": "Next",
                "dir1": "Dir 1",
                "dir2": "Dir 2",
                "dir3": "Dir 3",
                "apply_selection": "Apply Selection",
                "not_acquired": "Not Acquired",
                "polygon_select": "Polygon Select",
                "apply_polygon": "Apply Polygon",
                "export": "Export",
                "reassort": "Reassort",
                "suppress": "Suppress",
                "define_classes": "Define Classes of Interest",
                "edit_references": "Edit References",
                "new_group": "New Group",
                "group_remaining": "Group Remaining Classes",
                "confirm": "Confirm",
                "cancel": "Cancel",
                "success_group": "Group '{group_name}' saved successfully.",
                "delete_group": "Delete group",
                "delete_class": "Delete class",
                "edit_group": "Edit group classes",
                "select_classes": "Select classes in '{group_name}'",
                "select_unselect": "Select/unselect classes. Confirm to save changes.",
                "no_row_selected": "No row selected.",
                "no_segmented_image": "No segmented image found in this triplet.",
                "legend": "Legend:",
                "csv": "CSV Export",  # fr: "Export CSV"
                "edit_class_groups": "Edit your class groups below. Click '+' to edit, 🗑 to delete, or 'New Group' to create a group.",  # fr: "Modifiez vos groupes ci-dessous. Cliquez sur '+' pour éditer, 🗑 pour supprimer, ou 'Nouveau groupe' pour créer un groupe."
                "all_the_classes": "All Classes",  # fr: "Toutes les classes"
                "groups_of_classes": "Groups of Classes",  # fr: "Groupes de classes"
                "group_remaining_classes": "Group Remaining Classes",  # fr: "Grouper les classes restantes"
                "group_remaining_classes_tooltip": "Group all remaining unassigned classes into a new group.",  # fr: "Grouper toutes les classes non assignées dans un nouveau groupe."
                "new_group_tooltip": "Create a new group of classes.",  # fr: "Créer un nouveau groupe de classes."
                "edit_group_classes": "Edit group classes",  # fr: "Modifier le groupe"
                "select_unselect_classes": "Select/unselect classes. Confirm to save changes.",  # fr: "Sélectionnez/désélectionnez les classes. Confirmez pour enregistrer."
                "class_name": "Class Name",  # fr: "Nom de la classe"
                "value": "Value",  # fr: "Valeur"
                # fr: "Ajouter"
                "instructions": "Enter the classes associated with their pixel brightness values as defined in your segmentation model.\n""Enter SUPPRESS to delete the last class.\n""Don't forget to also suppress your classes in groups of classes.",  # fr: "Instructions"
                "save": "Save",  # fr: "Enregistrer"
                "parameters_saved": "Parameters saved to {0}",  # fr: "Paramètres enregistrés dans {0}"
                "reference_saved": "Reference saved successfully.",  # fr: "Référence enregistrée avec succès."
                "polygon_defined": "Polygon defined.",  # fr: "Polygone défini."
                "polygon_already_defined": "Polygon already defined.",  # fr: "Polygone déjà défini."
                "polygon_selection_deactivated": "Polygon selection deactivated.",  # fr: "Sélection polygone désactivée."
                "polygon_selection_mode": "Polygon selection mode activated.",  # fr: "Mode sélection polygone activé."
                "cancel_polygon": "Cancel Polygon",  # fr: "Annuler le polygone"
                "rectangle_selection_cancelled": "Rectangle selection cancelled.",  # fr: "Sélection du rectangle annulée."
                "polygon_applied": "Polygon applied: {0}",  # fr: "Polygone appliqué : {0}"
                "select_4_points": "Please select 4 points for the polygon.",  # fr: "Veuillez sélectionner 4 points pour le polygone."
                "data_acquired": "Data acquired for {0}",  # fr: "Données acquises pour {0}"
                "index_out_of_range": "Index out of range. There are {0} images.",  # fr: "Index hors limites. Il y a {0} images."
                "invalid_index": "Invalid index entered.",  # fr: "Index invalide."
                "legend_title": "Legend:",  # fr: "Légende :"
                "marked_not_acquired": "Image '{0}' marked as not acquired.",  # fr: "Image '{0}' marquée comme non acquise."
                "picture_not_processed": "The picture has not been processed yet.",  # fr: "L'image n'a pas encore été traitée."
                "error_updating_csv": "Error updating CSV: {0}",  # fr: "Erreur lors de la mise à jour du CSV : {0}"
                "no_file_selected": "No file selected: {0}",  # fr: "Aucun fichier sélectionné : {0}"
                "invalid_json_structure": "Invalid JSON structure.",  # fr: "Structure JSON invalide."
                "loaded_reference": "Loaded reference from {0}",  # fr: "Référence chargée depuis {0}"
                "error_loading_file": "Error loading file: {0}",  # fr: "Erreur lors du chargement du fichier : {0}"
                "parameters_saved": "Parameters saved to {0}",  # fr: "Paramètres enregistrés dans {0}"
                "no_segmented_image": "No segmented image found in this triplet.",  # fr: "Aucune image segmentée trouvée dans ce triplet."
                "help": "Help",  # fr: "Aide"
                "help_text": "Here are some instructions on how to use the application...",  # fr: "Voici quelques instructions pour utiliser l'application..."
                "add": "Add",
            },
            "fr": {
                "load_directories": "Charger les répertoires",
                "load_reference": "Charger la référence",
                "set_reference": "Définir la référence",
                "group_species": "Grouper les espèces",
                "go": "Aller",
                "previous": "Précédent",
                "next": "Suivant",
                "dir1": "Répertoire 1",
                "dir2": "Répertoire 2",
                "dir3": "Répertoire 3",
                "apply_selection": "Appliquer la sélection",
                "not_acquired": "Non acquis",
                "polygon_select": "Sélection polygone",
                "apply_polygon": "Appliquer le polygone",
                "export": "Exporter",
                "reassort": "Trier",
                "suppress": "Supprimer",
                "define_classes": "Définir les classes d'intérêt",
                "edit_references": "Modifier les références",
                "new_group": "Nouveau groupe",
                "group_remaining": "Grouper les classes restantes",
                "confirm": "Confirmer",
                "cancel": "Annuler",
                "success_group": "Groupe '{group_name}' enregistré avec succès.",
                "delete_group": "Supprimer le groupe",
                "delete_class": "Supprimer la classe",
                "edit_group": "Modifier les classes du groupe",
                "select_classes": "Sélectionner les classes dans '{group_name}'",
                "select_unselect": "Sélectionner/désélectionner les classes. Confirmer pour enregistrer les modifications.",
                "no_row_selected": "Aucune ligne sélectionnée.",
                "no_segmented_image": "Aucune image segmentée trouvée dans ce triplet.",
                "legend": "légende:",
                "csv": "Exporter",  # fr: "Export CSV"
                "edit_class_groups": "Modifiez vos groupes ci-dessous. Cliquez sur '+' pour éditer, 🗑 pour supprimer, ou 'Nouveau groupe' pour créer un groupe.",  # fr: "Modifiez vos groupes ci-dessous. Cliquez sur '+' pour éditer, 🗑 pour supprimer, ou 'Nouveau groupe' pour créer un groupe."
                "all_the_classes": "Toutes les classes",  # fr: "Toutes les classes"
                "groups_of_classes": "Groupes de classes",  # fr: "Groupes de classes"
                "group_remaining_classes": "Grouper les classes restantes",  # fr: "Grouper les classes restantes"
                "group_remaining_classes_tooltip": "Grouper toutes les classes non assignées dans un nouveau groupe.",  # fr: "Grouper toutes les classes non assignées dans un nouveau groupe."
                "new_group_tooltip": "Créer un nouveau groupe de classes.",  # fr: "Créer un nouveau groupe de classes."
                "edit_group_classes": "Modifier les classes du groupe",  # fr: "Modifier le groupe"
                "select_unselect_classes": "Sélectionner/désélectionner les classes. Confirmer pour enregistrer les modifications.",  # fr: "Sélectionnez/désélectionnez les classes. Confirmez pour enregistrer."
                "class_name": "Nom de la classe",  # fr: "Nom de la classe"
                "value": "Valeur",  # fr: "Valeur"
                "add": "Ajouter",  # fr: "Ajouter"
                "instructions": "Rentrez les classes associées à leur valeur de luminosité de pixel comme définies dans votre modèle de segmentation.\n"" Entrez RETOUR pour supprimer la dernière classe.\n""Supprimez aussi votre classe dans les groupes de classes.",  # fr: "Instructions"
                "save": "Enregistrer",  # fr: "Enregistrer"
                "parameters_saved": "Paramètres enregistrés dans {0}",  # fr: "Paramètres enregistrés dans {0}"
                "reference_saved": "Référence enregistrée avec succès.",  # fr: "Référence enregistrée avec succès."
                "polygon_defined": "Polygone défini.",  # fr: "Polygone défini."
                "polygon_already_defined": "Polygone déjà défini.",  # fr: "Polygone déjà défini."
                "polygon_selection_deactivated": "Sélection polygone désactivée.",  # fr: "Sélection polygone désactivée."
                "polygon_selection_mode": "Mode sélection polygone activé.",  # fr: "Mode sélection polygone activé."
                "cancel_polygon": "Annuler le polygone",  # fr: "Annuler le polygone"
                "rectangle_selection_cancelled": "Sélection du rectangle annulée.",  # fr: "Sélection du rectangle annulée."
                "polygon_applied": "Polygone appliqué : {0}",  # fr: "Polygone appliqué : {0}"
                "select_4_points": "Veuillez sélectionner 4 points pour le polygone.",  # fr: "Veuillez sélectionner 4 points pour le polygone."
                "data_acquired": "Données acquises pour {0}",  # fr: "Données acquises pour {0}"
                "index_out_of_range": "Index hors limites. Il y a {0} images.",  # fr: "Index hors limites. Il y a {0} images."
                "invalid_index": "Index Invalide.",  # fr: "Index invalide."
                "legend_title": "Légende:",  # fr: "Légende :"
                "marked_not_acquired": "Image '{0}' marquée comme non acquise..",  # fr: "Image '{0}' marquée comme non acquise."
                "picture_not_processed": "L'image n'a pas encore été traitée.",  # fr: "L'image n'a pas encore été traitée."
                "error_updating_csv": "Erreur lors de la mise à jour du CSV : {0}",  # fr: "Erreur lors de la mise à jour du CSV : {0}"
                "no_file_selected": "Aucun fichier sélectionné: {0}",  # fr: "Aucun fichier sélectionné : {0}"
                "invalid_json_structure": "Structure JSON invalide.",  # fr: "Structure JSON invalide."
                "loaded_reference": "Référence chargée depuis {0}",  # fr: "Référence chargée depuis {0}"
                "error_loading_file": "Erreur lors du chargement du fichier : {0}",  # fr: "Erreur lors du chargement du fichier : {0}"
                "parameters_saved": "Paramètres enregistrés dans {0}",  # fr: "Paramètres enregistrés dans {0}"
                "no_segmented_image": "Aucune image segmentée trouvée dans ce triplet.",  # fr: "Aucune image segmentée trouvée dans ce triplet."
                "help": "Aide",  # fr: "Aide"
                "help_text": "Voici quelques instructions pour utiliser l'application...",  # fr: "Voici quelques instructions pour utiliser l'application..."
                "add": "Ajouter"
            }
        }
        self.current_language = "en"

        #Buttons icons variables
        self.plus_icon, self.trash_icon = self.Find_Icons()

# UI setup

        # Initialize the main window
        self.root = file_root
        self.root.title("Image Viewer with Rectangle Selection")

        # Create the notebook (tab control)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
    # ---Image viewer tab---
        self.main_tab = tk.Frame(self.notebook)
        self.notebook.add(self.main_tab, text="Image Viewer")

       # Create container frame for canvas and scrollbars
        container = tk.Frame(self.main_tab) # Create a container frame to hold the canvas and scrollbars
        container.pack(fill=tk.BOTH, expand=True)  # Fills available space


        # Create top navigation frame
        # This frame will hold the buttons for loading directories, reference images, etc.
        self.top_nav_frame = tk.Frame(container)
        self.top_nav_frame.pack(side=tk.TOP, fill=tk.X, anchor="n")

        # Button to load images from the selected directories
        self.load_button = tk.Button(self.top_nav_frame, text=self.languages[self.current_language]["load_directories"], command=self.load_directories)
        self.load_button.pack(side=tk.LEFT)
        #Button to load a set of references already defined, associated with the segmented images
        self.load_ref_button = tk.Button(self.top_nav_frame, text=self.languages[self.current_language]["load_reference"], command=self.load_reference)
        self.load_ref_button.pack(side=tk.LEFT)
        # Button to edit references associated to the segmented images
        self.ref_button = tk.Button(self.top_nav_frame, text=self.languages[self.current_language]["set_reference"], command=self.edit_reference)
        self.ref_button.pack(side=tk.LEFT)
        # Button to define classes of interest, grouping classes associated with the segmented images
        self.group_species_button = tk.Button(self.top_nav_frame, text=self.languages[self.current_language]["group_species"], command=self.define_classes_of_interest)
        self.group_species_button.pack(side=tk.LEFT)

        # Language selection button (right side)
        self.language_var = tk.StringVar(value="English" if self.current_language == "en" else "Français")
        def update_language_button_text(*args):
            if self.language_var.get() == "en":
                self.language_var.set("English")
            elif self.language_var.get() == "fr":
                self.language_var.set("Français")
        self.language_button = ttk.OptionMenu(
            self.top_nav_frame, self.language_var,
            "English" if self.current_language == "en" else "Français",
            "English", "Français",
            command=lambda val: self.set_language("en" if val == "English" else "fr")
        )
        self.language_button.pack(side=tk.RIGHT)
        self.language_var.trace_add("write", update_language_button_text)

        self.help_button = tk.Button(self.top_nav_frame, text=self.languages[self.current_language]["help"], command=self.show_help)
        self.help_button.pack(side=tk.LEFT)

        # Create bottom navigation frame
        self.bottom_nav_frame = tk.Frame(self.main_tab)
        self.bottom_nav_frame.pack(side=tk.TOP, fill=tk.X, anchor="n")  # Only fill horizontally, anchor to top
        # Entry and button to jump to a specific image index
        self.index_entry = tk.Entry(self.bottom_nav_frame, width=5)
        self.index_entry.pack(side=tk.LEFT)
        self.index_entry.bind('<Return>', lambda _: self.go_to_image_index())  # Only triggers when typing in the entry
        self.go_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["go"], command=self.go_to_image_index)
        self.go_button.pack(side=tk.LEFT)
        # Navigation buttons to go to previous or next images
        self.prev_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["previous"], command=self.show_previous_image)
        self.prev_button.pack(side=tk.LEFT)
        self.next_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["next"], command=self.show_next_image)
        self.next_button.pack(side=tk.LEFT)
        # Directory navigation buttons
        self.dir1_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["dir1"], command=lambda: self.set_directory('dir1'))
        self.dir1_button.pack(side=tk.LEFT)
        self.dir2_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["dir2"], command=lambda: self.set_directory('dir2'))
        self.dir2_button.pack(side=tk.LEFT)
        self.dir3_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["dir3"], command=lambda: self.set_directory('dir3'))
        self.dir3_button.pack(side=tk.LEFT)

        # Add apply selection button
        self.apply_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["apply_selection"], command=self.apply_selection_to_homologous_images)
        self.apply_button.pack(side=tk.LEFT)
       
        # Button to set a measurement as "not acquired" ("na")
        self.not_acquired_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["not_acquired"], command=self.on_not_acquired)
        self.not_acquired_button.pack(side=tk.LEFT)
       
        # Add polygon selection button
        self.polygon_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["polygon_select"],
                                    command=self.toggle_polygon_selection)
        self.polygon_button.pack(side=tk.LEFT)

        self.apply_polygon_button = tk.Button(self.bottom_nav_frame, text=self.languages[self.current_language]["apply_polygon"],
                                            command=self.apply_polygon_selection)
        self.apply_polygon_button.pack(side=tk.LEFT)

        # Status bar
        self.status = tk.Label(self.bottom_nav_frame, text="", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status.pack(side=tk.LEFT, fill=tk.X, padx=5, pady=5, expand=True)
                
        # Create canvas with light gray background
        self.canvas = tk.Canvas(container, width=1200, height=650, bg='lightgray') 
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        # Right-click to cancel rectangle selection
        self.canvas.bind("<Button-3>", self.cancel_rectangle_selection) 
        self.canvas.bind("<Left>", lambda e: self.prev_button.invoke())
        self.canvas.bind("<Right>", lambda e: self.next_button.invoke()) 
        
        def canvas_enter_handler(event):
            if self.is_drawing_polygon == True:
                print("Canvas enter handler called")
                if len(self.polygon_points) == 4:
                    self.apply_polygon_button.invoke()
                else:
                    self.status.config(text=self.languages[self.current_language]["select_4_points"])
            else:
                self.apply_button.invoke()
        
        self.canvas.bind("<Return>", canvas_enter_handler)
        # Create scrollbar for vertical scrolling
        self.scroll_y = tk.Scrollbar(container, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.config(yscrollcommand=self.scroll_y.set)
        self.scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind mouse events
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        # Bind window resize event
        self.root.bind("<Configure>", self.on_window_resize)

        #--- End of Image viewer tab setup ---
        


        # --- CSV tab ---
        self.second_tab = tk.Frame(self.notebook)
        self.notebook.add(self.second_tab, text=self.languages[self.current_language]["csv"])  # Tab for CSV export


        # Navigation frame for CSV tab
        self.csv_nav_frame = tk.Frame(self.second_tab)
        self.csv_nav_frame.pack(side=tk.TOP, fill=tk.X, anchor="n")
        # Button to export cropped information to CSV
        self.export_button = tk.Button(self.csv_nav_frame, text=self.languages[self.current_language]["export"], command=self.export_cropped_info)
        self.export_button.pack(side=tk.LEFT, padx=5, pady=5)
        # Button to reassort cropped information
        self.reassort_button = tk.Button(self.csv_nav_frame, text=self.languages[self.current_language]["reassort"], command=self.reassort_cropped_info)
        self.reassort_button.pack(side=tk.LEFT, padx=5, pady=5)
        # Button to suppress selected row in CSV
        self.suppress_button = tk.Button(self.csv_nav_frame, text=self.languages[self.current_language]["suppress"], command=self.suppress_selected_row)
        self.suppress_button.pack(side=tk.LEFT, padx=5, pady=5)
        # Button to erase all output folder contents
        self.erase_all_button = tk.Button(
        self.csv_nav_frame, text="ERASE ALL", bg="red", fg="white", command=self.erase_all_output_folder)
        self.erase_all_button.pack(side=tk.LEFT, padx=5, pady=5)
        # Frame for CSV table
        self.csv_table_frame = tk.Frame(self.second_tab)
        self.csv_table_frame.pack(fill=tk.BOTH, expand=True)

        # Table widget (Treeview)
        self.csv_tree = None

        # Show CSV if available
        self.show_csv_table()

        #--- End of CSV tab setup ---

        # Load segmentation index and class names during initialisation
        self.try_load_reference_json()
        self.load_ref_group()
        self.try_auto_load_directories()

# Language management
    def set_language(self, lang):
        if lang in self.languages:
            self.current_language = lang
            self.update_language()

    def update_language(self):
        lang = self.languages[self.current_language]
        # Update button texts
        self.load_button.config(text=lang["load_directories"])
        self.load_ref_button.config(text=lang["load_reference"])
        self.ref_button.config(text=lang["set_reference"])
        self.group_species_button.config(text=lang["group_species"])
        self.go_button.config(text=lang["go"])
        self.prev_button.config(text=lang["previous"])
        self.next_button.config(text=lang["next"])
        self.dir1_button.config(text=lang["dir1"])
        self.dir2_button.config(text=lang["dir2"])
        self.dir3_button.config(text=lang["dir3"])
        self.apply_button.config(text=lang["apply_selection"])
        self.not_acquired_button.config(text=lang["not_acquired"])
        self.polygon_button.config(text=lang["polygon_select"])
        self.apply_polygon_button.config(text=lang["apply_polygon"])
        self.export_button.config(text=lang["export"])
        self.reassort_button.config(text=lang["reassort"])
        self.suppress_button.config(text=lang["suppress"])
         
        # Functions to handle window resize, mouse events, and image display

# Load Resources
    def load_icon(self, path, size=(25, 25)):
        try:
            print(f"Trying to load icon at: {path}")
            img = Image.open(path)
            img = img.resize(size, Image.Resampling.LANCZOS)
            print(f"Loaded icon: {path}")
            return ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Failed to load icon at {path}: {e}")
            return None

    def Find_Icons(self):
        # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            plus_icon_path = os.path.join(root_dir, "icons", "plus_icon.png")
            trash_icon_path = os.path.join(root_dir, "icons", "trash_icon.png")
        else:
            plus_icon_path = os.path.join(script_dir, "icons", "plus_icon.png")
            trash_icon_path = os.path.join(script_dir, "icons", "trash_icon.png")
        return self.load_icon(plus_icon_path), self.load_icon(trash_icon_path)

    def show_help(self):
        # Determine language and folder
        lang_folder = "diapos_ScanCrop_En" if self.current_language == "en" else "diapos_ScanCrop_FR"
        script_dir = os.path.dirname(os.path.abspath(__file__))
        help_dir = os.path.join(script_dir, "Help_documents", lang_folder)
        image_names = [f"HELPSCANCROP.{i:03d}.jpeg" for i in range(1, 9)]
        image_paths = [os.path.join(help_dir, name) for name in image_names]

        # Create help window
        help_win = tk.Toplevel(self.root)
        help_win.title(self.languages[self.current_language]["help"])
        help_win.geometry("900x700")
        help_win.resizable(True, True)

        # State for slideshow
        state = {"idx": 0, "images": [], "img_labels": []}

        # Load images
        for path in image_paths:
            try:
                img = Image.open(path)
                img = img.resize((850, 600), Image.Resampling.LANCZOS)
                tk_img = ImageTk.PhotoImage(img)
                state["images"].append(tk_img)
            except Exception as e:
                print(f"Could not load help image: {path} ({e})")
                state["images"].append(None)

        # Display area
        img_label = tk.Label(help_win)
        img_label.pack(pady=10)
        state["img_labels"].append(img_label)

        # Navigation
        def show_slide(idx):
            if 0 <= idx < len(state["images"]):
                img = state["images"][idx]
                if img:
                    img_label.config(image=img)
                    img_label.image = img
                else:
                    img_label.config(text="Image not found", image="")
                slide_label.config(text=f"{idx+1}/8")
                state["idx"] = idx

        def prev_slide():
            if state["idx"] > 0:
                show_slide(state["idx"] - 1)

        def next_slide():
            if state["idx"] < len(state["images"]) - 1:
                show_slide(state["idx"] + 1)

        nav_frame = tk.Frame(help_win)
        nav_frame.pack(pady=5)
        prev_btn = tk.Button(nav_frame, text="<<", command=prev_slide)
        prev_btn.pack(side=tk.LEFT, padx=10)
        slide_label = tk.Label(nav_frame, text="1/8")
        slide_label.pack(side=tk.LEFT)
        next_btn = tk.Button(nav_frame, text=">>", command=next_slide)
        next_btn.pack(side=tk.LEFT, padx=10)
        close_btn = tk.Button(nav_frame, text=self.languages[self.current_language]["cancel"], command=help_win.destroy)
        close_btn.pack(side=tk.LEFT, padx=10)

        show_slide(0)

# UI Events
    def on_window_resize(self, event):
        pass

    def on_press(self, event):
        self.canvas.focus_set()
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        if self.is_drawing_polygon:
            self.rect_start = None  # Reset rectangle start point
            # Only allow up to 4 points
            if len(self.polygon_points) < 4:
                if 0 <= canvas_x < self.displayed_width and 0 <= canvas_y < self.displayed_height:
                    self.polygon_points.append((canvas_x, canvas_y))
                    self.draw_polygon_and_markers()
                    if len(self.polygon_points) == 4:
                        self.status.config(text=self.languages[self.current_language]["polygon_defined"])
                        self.draw_polygon_and_markers()
            else:
                self.status.config(text=self.languages[self.current_language]["polygon_already_defined"])
            return  # Don't do rectangle selection if in polygon mode
        else:
            if 0 <= canvas_x < self.displayed_width and 0 <= canvas_y < self.displayed_height:
                self.rect_start = (canvas_x, canvas_y)
        if self.rect_id:
            self.canvas.delete(self.rect_id)
            self.rect_id = None

    def on_drag(self, event):
        if getattr(self, 'is_marker_dragging', False):
            return  # Skip rectangle drag if marker is being dragged
        if self.rect_start:
            canvas_x = self.canvas.canvasx(event.x)
            canvas_y = self.canvas.canvasy(event.y)
            self.rect_end = (canvas_x, canvas_y)
            if self.rect_id:
                self.canvas.delete(self.rect_id)
            # Create rectangle in image coordinates
            canvas_rect_id = self.canvas.create_rectangle(
                self.rect_start[0], self.rect_start[1],
                self.rect_end[0], self.rect_end[1],
                outline='red'
            )
            self.rect_id = canvas_rect_id

    def on_release(self, event):
        print("on_release called")
        if self.rect_start and self.rect_end and hasattr(self, 'current_image_index'):
            x1, y1 = self.rect_start
            x2, y2 = self.rect_end

            # Assurez-vous que x2 est supérieur à x1 et y2 est supérieur à y1
            if x2 < x1:
                x1, x2 = x2, x1
            if y2 < y1:
                y1, y2 = y2, y1
            x1 = max(0, x1)
            x2 = min(self.displayed_width, x2)
            y1 = max(0, y1)
            y2 = min(self.displayed_height, y2)
            # Obtenez l'image originale pour calculer le facteur de réduction
            file_path = self.paired_files[self.current_image_index][0]  # Prendre le premier fichier du triplet
            original_img = Image.open(file_path)
            original_width, original_height = original_img.size

            # Calculer le facteur de réduction
            scale_factor_x = original_width / self.displayed_width
            scale_factor_y = original_height / self.displayed_height

            # Appliquer le facteur de réduction aux coordonnées de sélection
            original_x1 = int(x1 * scale_factor_x)
            original_y1 = int(y1 * scale_factor_y)
            original_x2 = int(x2 * scale_factor_x)
            original_y2 = int(y2 * scale_factor_y)

            # Assurez-vous que les coordonnées finales sont dans le bon ordre
            if original_x2 < original_x1:
                original_x1, original_x2 = original_x2, original_x1
            if original_y2 < original_y1:
                original_y1, original_y2 = original_y2, original_y1

            # Stockez le rectangle de sélection avec les coordonnées corrigées
            self.selection_rect = (original_x1, original_y1, original_x2, original_y2)
            print(f"Selection rectangle: {self.selection_rect}")

    def on_marker_press(self, event, idx):
        self.dragging_marker_idx = idx
        self.is_marker_dragging = True

    def cancel_rectangle_selection(self, event=None):
        """Cancel the current rectangle selection and reset related attributes."""
        self.rect_start = None
        self.rect_end = None
        if self.rect_id:
            self.canvas.delete(self.rect_id)
            self.rect_id = None
        self.selection_rect = None
        self.status.config(text=self.languages[self.current_language]["rectangle_selection_cancelled"])

 # CSV table UI
    def show_csv_table(self, scroll_yview=None):

        shade1 = "#FFD580"  # light orange
        shade2 = "#FFB347"  # medium orange
        shade3 = "#FF8C00"  # dark orange
        white  = "#FFFFFF"
        
        # Remove previous tree if exists
        if self.csv_tree:
            self.csv_tree.destroy()
            self.csv_tree = None

        # Remove previous scrollbars if they exist
        if hasattr(self, 'csv_scroll_x') and self.csv_scroll_x:
            self.csv_scroll_x.destroy()
            self.csv_scroll_x = None
        if hasattr(self, 'csv_scroll_y') and self.csv_scroll_y:
            self.csv_scroll_y.destroy()
            self.csv_scroll_y = None

        # Find CSV path
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            csv_path = os.path.join(root_dir, "output", "cropped_info.csv")
        else:
            csv_path = os.path.join(script_dir, "cropped_info.csv")
        print(f"Trying to display CSV at: {csv_path}")

        # If file not found, clear the frame and return
        if not os.path.exists(csv_path):
            print("CSV file not found.")
            for widget in self.csv_table_frame.winfo_children():
                widget.destroy()
            return

        # Read CSV and display in Treeview
        try:
            df = pd.read_csv(csv_path)
            print(f"CSV loaded, shape: {df.shape}")
            if df.empty:
                for widget in self.csv_table_frame.winfo_children():
                    widget.destroy()
                return
            
            # Insert index column as first column
            df.insert(0, "index", range(1, len(df) + 1))

            # Create Treeview with columns based on DataFrame
            self.csv_tree = ttk.Treeview(self.csv_table_frame, columns=list(df.columns), show='headings')
            
            # Set column headings and widths
            for i, col in enumerate(df.columns):
                stretch = (i == len(df.columns) - 1)
                self.csv_tree.heading(col, text=col)
                width = 60 if col == "index" else 120 if col == "image_name" else 100
                self.csv_tree.column(col, width=width, anchor=tk.CENTER, stretch=stretch)
            # Set column colors
            self.csv_tree.tag_configure('orange1', background=shade1)
            self.csv_tree.tag_configure('orange2', background=shade2)
            self.csv_tree.tag_configure('orange3', background=shade3)
            self.csv_tree.tag_configure('white', background=white)

            # Insert rows into the Treeview with appropriate color tags
            for idx, (_, row) in enumerate(df.iterrows()):
                image_name = str(row["image_name"])
                # Extract the last number before .png
                import re
                match = re.search(r'(\d+)\.png$', image_name)
                if match:
                    last_num = match.group(1)
                    if last_num == "1":
                        tag = 'orange1'
                    elif last_num == "2":
                        tag = 'orange2'
                    elif last_num == "3":
                        tag = 'orange3'
                    else:
                        tag = 'white'
                else:
                    tag = 'white'
                self.csv_tree.insert('', tk.END, values=list(row), tags=(tag,))

            # Create scrollbars
            self.csv_scroll_x = tk.Scrollbar(self.csv_table_frame, orient=tk.HORIZONTAL, command=self.csv_tree.xview)
            self.csv_scroll_y = tk.Scrollbar(self.csv_table_frame, orient=tk.VERTICAL, command=self.csv_tree.yview)
            self.csv_tree.configure(xscrollcommand=self.csv_scroll_x.set, yscrollcommand=self.csv_scroll_y.set)

            # Layout: grid for proper alignment
            self.csv_tree.grid(row=0, column=0, sticky="nsew")
            self.csv_scroll_y.grid(row=0, column=1, sticky="ns")
            self.csv_scroll_x.grid(row=1, column=0, sticky="ew")

            self.csv_table_frame.grid_rowconfigure(0, weight=1)
            self.csv_table_frame.grid_columnconfigure(0, weight=1)

                # Restore yview if provided
            if scroll_yview is not None:
                self.csv_tree.yview_moveto(scroll_yview[0])

            print("CSV displayed in Treeview.")
        except Exception as e:
            print(f"Error displaying CSV: {e}")
            for widget in self.csv_table_frame.winfo_children():
                widget.destroy()

    def suppress_selected_row(self):
        """
        Delete the selected row from the CSV file and update the display.
        """
        selected = self.csv_tree.selection()
        if not selected:
            messagebox.showinfo("Suppress", "No row selected.")
            return

        # Save current yview position
        yview = self.csv_tree.yview()

        # Get the image_name (first column) of the selected row
        selected_row = self.csv_tree.item(selected[0])['values']
        if not selected_row:
            messagebox.showinfo("Suppress", "Could not retrieve selected row.")
            return
        image_name = selected_row[0]

        # Find CSV path
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            csv_path = os.path.join(root_dir, "output", "cropped_info.csv")
        else:
            csv_path = os.path.join(script_dir, "cropped_info.csv")

        if not os.path.exists(csv_path):
            messagebox.showerror("Suppress Error", "cropped_info.csv not found.")
            return

        # Read and filter out the selected row
        try:
            with open(csv_path, 'r', newline='', encoding="utf-8") as f:
                reader = list(csv.reader(f))
                if not reader:
                    messagebox.showinfo("Suppress", "CSV file is empty.")
                    return
                header = reader[0]
                rows = [row for row in reader[1:] if row and row[0] != image_name]
            with open(csv_path, 'w', newline='', encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(header)
                writer.writerows(rows)
            messagebox.showinfo("Suppress", f"Row with image name '{image_name}' deleted.")
            # Pass the yview position to show_csv_table
            self.show_csv_table(scroll_yview=yview)
            self.show_csv_table()
        except Exception as e:
            messagebox.showerror("Suppress Error", f"Failed to suppress row: {e}")

    def export_cropped_info(self):
                # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            output_dir = os.path.join(root_dir, "output")
        else:
            output_dir = os.path.join(script_dir, "output")

        if not os.path.exists(output_dir):
            messagebox.showerror("Export Error", "Output folder not found.")
            return

        # Ask user for export destination folder
        export_dir = filedialog.askdirectory(
            title="Select destination folder for export"
        )
        if export_dir:
            try:
                dest = os.path.join(export_dir, "output")
                if os.path.exists(dest):
                    shutil.rmtree(dest)
                shutil.copytree(output_dir, dest)
                messagebox.showinfo("Export", f"Exported output folder to {dest}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export: {e}")

    def erase_all_output_folder(self):
        # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            output_dir = os.path.join(root_dir, "output")
        else:
            output_dir = os.path.join(script_dir, "output")

        if not os.path.exists(output_dir):
            messagebox.showinfo("Erase All", "Output folder not found.")
            return

        answer = messagebox.askyesno("ERASE ALL", "Are you sure you want to ERASE ALL files in the output folder? This cannot be undone!")
        if answer:
            try:
                for filename in os.listdir(output_dir):
                    file_path = os.path.join(output_dir, filename)
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                messagebox.showinfo("ERASE ALL", "Output folder has been emptied.")
                self.show_csv_table()
            except Exception as e:
                messagebox.showerror("ERASE ALL", f"Failed to erase output folder: {e}")

    # Polygon selection functions
    def on_marker_drag(self, event, idx):
        r = 6
        if self.is_marker_dragging and self.dragging_marker_idx is not None:
            # Update marker position
            canvas_x = self.canvas.canvasx(event.x)
            canvas_y = self.canvas.canvasy(event.y)
            self.polygon_points[self.dragging_marker_idx] = (canvas_x, canvas_y)
            self.canvas.coords(self.polygon_marker_ids[self.dragging_marker_idx],
                           canvas_x - r, canvas_y - r,
                           canvas_x + r, canvas_y + r)

    def on_marker_release(self, event, idx):
          # Update marker position on release
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        self.polygon_points[idx] = (canvas_x, canvas_y)
        self.draw_polygon_and_markers()
        self.dragging_marker_idx = None
        self.is_marker_dragging = False

    def toggle_polygon_selection(self):
        if self.is_drawing_polygon:
            # Deactivate polygon selection
            self.is_drawing_polygon = False
            self.polygon_points = []
            if self.polygon_id:
                self.canvas.delete(self.polygon_id)
                self.polygon_id = None
            for marker_id in getattr(self, 'polygon_marker_ids', []):
                self.canvas.delete(marker_id)
            self.polygon_marker_ids = []
            self.polygon_button.config(text=self.languages[self.current_language]["polygon_select"])
            self.status.config(text=self.languages[self.current_language]["polygon_selection_deactivated"])
            print(f"Polygon selection deactivated. current state: {self.is_drawing_polygon}")
        else:
            # Activate polygon selection
            self.is_drawing_polygon = True
            self.polygon_points = []
            if self.polygon_id:
                self.canvas.delete(self.polygon_id)
                self.polygon_id = None
            for marker_id in getattr(self, 'polygon_marker_ids', []):
                self.canvas.delete(marker_id)
            self.polygon_marker_ids = []
            self.polygon_button.config(text=self.languages[self.current_language]["cancel_polygon"])
            self.status.config(text=self.languages[self.current_language]["polygon_selection_mode"])
            print(f"Polygon selection activated. current state: {self.is_drawing_polygon}")

    def start_polygon_selection(self):
            """Activate polygon selection mode."""
            self.is_drawing_polygon = True
            self.polygon_points = []
            if self.polygon_id:
                self.canvas.delete(self.polygon_id)
                self.polygon_id = None
            self.status.config(text=self.languages[self.current_language]["polygon_selection_mode"])

    def draw_polygon_and_markers(self):
        """Draw the polygon and draggable markers on the canvas."""
        # Remove old polygon and markers
        if self.polygon_id:
            self.canvas.delete(self.polygon_id)
            self.polygon_id = None
        for marker_id in getattr(self, 'polygon_marker_ids', []):
            self.canvas.delete(marker_id)
        self.polygon_marker_ids = []

        # Draw polygon if at least 2 points
        if len(self.polygon_points) > 1:
            self.polygon_id = self.canvas.create_polygon(
                *sum(self.polygon_points, ()), outline='blue', fill='', width=2
            )

        # Draw markers
        for idx, (x, y) in enumerate(self.polygon_points):
            r = 6  # Radius of the marker
            marker_id = self.canvas.create_oval(
                x-r, y-r, x+r, y+r, fill='#FFD580', outline='black', width=2, tags=f"poly_marker_{idx}"
            )
            self.polygon_marker_ids.append(marker_id)
            
            # Bind mouse events for dragging
            self.canvas.tag_bind(marker_id, "<ButtonPress-1>", lambda e, i=idx: self.on_marker_press(e, i))
            self.canvas.tag_bind(marker_id, "<B1-Motion>", lambda e, i=idx: self.on_marker_drag(e, i))
            self.canvas.tag_bind(marker_id, "<ButtonRelease-1>", lambda e, i=idx: self.on_marker_release(e, i))

    # Visuals display functions (pictures, class visualisation and legend)
    def show_image(self):
            # Cancel polygon selection if active
        if getattr(self, 'is_drawing_polygon', False):
            self.toggle_polygon_selection()
        if not hasattr(self, 'paired_files') or not hasattr(self, 'directory_paths') or not hasattr(self, 'current_directory'):
            print("Directories or paired files not loaded yet")
            return

        if not self.paired_files:
            print("No paired files to show")
            return

        if self.current_image_index < 0 or self.current_image_index >= len(self.paired_files):
            print(f"Invalid image index: {self.current_image_index}")
            return

        try:
            dir_key = self.current_directory
            if dir_key == 'dir1':
                index_in_pair = 0
            elif dir_key == 'dir2':
                index_in_pair = 1
            elif dir_key == 'dir3':
                index_in_pair = 2
            else:
                print(f"Invalid directory key: {dir_key}")
                return

            file_path = self.paired_files[self.current_image_index][index_in_pair]
            print(f"Attempting to load image: {file_path}")

            img = Image.open(file_path).convert('RGB')
            print(f"Image loaded successfully. Size: {img.width}x{img.height}")

            # Resize image to height=600, width proportional
            original_width, original_height = img.width, img.height
            display_height = 600
            display_width = int(original_width * (display_height / original_height))
            img = img.resize((display_width, display_height), Image.Resampling.LANCZOS)
            self.displayed_width = display_width
            self.displayed_height = display_height

            self.tk_img = ImageTk.PhotoImage(img)
            self.image_references.append(self.tk_img)
            print("PhotoImage created successfully")

            # Clear canvas
            self.canvas.delete("all")

            # Display image at the new size
            image_id = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_img)
            print(f"Image displayed on canvas with ID: {image_id}")

            # Force update of the canvas
            self.canvas.update_idletasks()
            print("Canvas updated")

            # Set scroll region to the new image dimensions
            self.canvas.config(scrollregion=(0, 0, display_width, display_height))
            print("Scroll region set")

            # Reset view to top-left
            self.canvas.xview_moveto(0)
            self.canvas.yview_moveto(0)
            print("View reset to top-left")

            # Print canvas configuration
            print(f"Canvas width: {self.canvas.winfo_width()}, height: {self.canvas.winfo_height()}")
            print(f"Canvas scroll region: {self.canvas.cget('scrollregion')}")

            # Update status
            file_name = os.path.basename(file_path)
            status_text = f"Directory: {self.current_directory}, Image {self.current_image_index + 1}/{len(self.paired_files)}: {file_name} ({display_width}x{display_height})"
            self.status.config(text=status_text)

            if self.rect_start and self.rect_end and hasattr(self, 'current_image_index'):
                # If a rectangle selection exists, draw it on the canvas
                x1, y1 = self.rect_start
                x2, y2 = self.rect_end

                # Ensure coordinates are within bounds
                x1 = max(0, min(x1, display_width))
                x2 = max(0, min(x2, display_width))
                y1 = max(0, min(y1, display_height))
                y2 = max(0, min(y2, display_height))

                # Draw the rectangle on the canvas
                self.rect_id = self.canvas.create_rectangle(x1, y1, x2, y2, outline='red', width=2)
                print(f"Rectangle drawn: ({x1}, {y1}), ({x2}, {y2})")

            # Display class visualization and update index entry
            self.display_class_visualization()
            self.update_index_entry()

        except Exception as e:
            print(f"Error loading image: {e}")

    def display_class_visualization(self):
        # Remove old image and legend if they exist
        if hasattr(self, 'vis_image_id'):
            self.canvas.delete(self.vis_image_id)
        if hasattr(self, 'legend_items'):
            for item in self.legend_items:
                self.canvas.delete(item)
        self.legend_items = []

        # Get the file path triplet
        file_path_triplet = self.paired_files[self.current_image_index]

        # Extract names without extensions
        names_without_ext = []
        for path in file_path_triplet:
            base_name = os.path.basename(path)
            name_without_ext = os.path.splitext(base_name)[0]
            names_without_ext.append(name_without_ext)

        # Find the shortest name (or first if tie)
        min_length = min(len(name) for name in names_without_ext)
        shortest_names = [name for name in names_without_ext if len(name) == min_length]
        base_prefix = shortest_names[0]

        # Build the path to the visualization image
        output_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "output",
            "Class_visualisation",
            f"{base_prefix}_class_visualisation.png"
        )

        print(f"Looking for visualization image at: {output_path}")
        if os.path.exists(output_path):
            try:
                with Image.open(output_path) as vis_img:
                    vis_img = vis_img.convert('RGB')
                    vis_width, vis_height = vis_img.size
                    print(f"Visualization image loaded. Size: {vis_width}x{vis_height}")
                    if vis_width > 600 or vis_height > 600:
                        ratio = min(600 / vis_width, 600 / vis_height)
                        new_size = (int(vis_width * ratio), int(vis_height * ratio))
                        vis_img = vis_img.resize(new_size, Image.Resampling.LANCZOS)
                        vis_width, vis_height = new_size
                        print(f"Resized visualization image to: {vis_width}x{vis_height}")
                    y_offset = (600 - vis_height) // 2
                    pos_x = self.displayed_width + 100 - 100 * (vis_width / 600)
                    pos_y = y_offset
                    self.vis_tk_img = ImageTk.PhotoImage(vis_img)
                    self.image_references.append(self.vis_tk_img)
                    self.vis_image_id = self.canvas.create_image(pos_x, pos_y, anchor=tk.NW, image=self.vis_tk_img)
                    self.canvas.create_rectangle(self.displayed_width, 0, self.displayed_width + 600, 600, outline="black", width=2, tags="border")
                    self.display_legend()
            except Exception as e:
                print(f"Error loading visualization image: {e}")
        else:
            print(f"Visualization image not found: {output_path}")
    
    def display_legend(self):
        """Display the legend for class groups with their associated colors"""
        if not hasattr(self, 'ref_group_data') or not self.ref_group_data:
            print("No class group data available to display legend")
            return

        print("Displaying legend for class groups")

        # Default colors (each color corresponds to a class group)
        default_colors = [
            (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255),
            (0, 255, 255), (255, 128, 0), (128, 0, 255), (0, 255, 128), (255, 0, 128),
            (128, 255, 0), (0, 128, 255), (255, 128, 128), (128, 128, 255), (255, 128, 255),
            (128, 255, 255), (192, 192, 192), (128, 128, 128), (100, 149, 237), (220, 20, 60),
            (0, 191, 255), (184, 134, 11), (165, 42, 42), (0, 128, 0), (178, 34, 34),
        ]

        # Layout parameters
        max_items_per_column = 15  # Maximum number of groups per column
        column_width = 200  # Reduced width since we only display groups
        item_height = 25  # Height per group

        # Calculate the number of class groups
        if isinstance(self.ref_group_data, dict):
            num_groups = len(self.ref_group_data)
        else:
            num_groups = 0
            return

        # Calculate the number of columns needed
        num_columns = (num_groups + max_items_per_column - 1) // max_items_per_column
        total_legend_width = num_columns * column_width
        legend_x_start = self.displayed_width + 600 - total_legend_width   # Starting position to the right of the main image
        legend_y_start = 20  # Below the image area
        # Calculate the total height needed
        items_per_column = min(max_items_per_column, num_groups)
        legend_height = items_per_column * item_height + 40  # Height for groups only

        # Create a background for the legend that covers all columns
        legend_bg = self.canvas.create_rectangle(
            legend_x_start - 10, legend_y_start - 20,
            legend_x_start + total_legend_width - 20, legend_y_start + legend_height + 20,
            fill="white", outline="black", tags="legend_bg"
        )
        self.legend_items = [legend_bg]

        # Title of the legend (centered across the entire width)
        title_id = self.canvas.create_text(
            legend_x_start + total_legend_width // 2 - 10, legend_y_start - 10,
            text=self.languages[self.current_language]["legend_title"], font=('Arial', 12, 'bold')
        )
        self.legend_items.append(title_id)

        # Display each class group with its color
        if isinstance(self.ref_group_data, dict):
            # Create a sorted list of groups for consistent display
            group_list = list(self.ref_group_data.items())

            # Display each group in its column
            for i, (group_name, classes) in enumerate(group_list):
                column = i // max_items_per_column
                row_in_column = i % max_items_per_column

                # Calculate the position for this group
                x_pos = legend_x_start + column * column_width
                y_pos = legend_y_start + row_in_column * item_height

                # Use a different color for each group
                color = default_colors[i % len(default_colors)]
                color_hex = "#{:02x}{:02x}{:02x}".format(color[0], color[1], color[2])

                # Rectangle for the group
                rect_id = self.canvas.create_rectangle(
                    x_pos, y_pos,
                    x_pos + 20, y_pos + 20,
                    fill=color_hex, outline="black", tags="legend"
                )

                # Group name in bold
                group_text_id = self.canvas.create_text(
                    x_pos + 30, y_pos + 10,
                    text=f"{group_name}",  # Without the colons now
                    anchor=tk.W,
                    font=('Arial', 10, 'bold'), tags="legend"
                )

                # Add the group to the list of items
                self.legend_items.extend([rect_id, group_text_id])

        # Update the scroll region if necessary
        current_scrollregion = self.canvas.cget("scrollregion")
        if current_scrollregion:
            try:
                x0, y0, x1, y1 = map(int, current_scrollregion.split())
                new_y1 = max(y1, legend_y_start + legend_height + 30)
                self.canvas.config(scrollregion=(x0, y0, x1, new_y1))
            except Exception as e:
                print(f"Error updating scroll region: {e}")

        print(f"Legend displayed with {num_groups} class groups in {num_columns} columns")

    def show_previous_image(self):
        if not hasattr(self, 'paired_files') or not self.paired_files:
            print("No images loaded")
            return
        if self.current_image_index > 0:
            self.current_image_index -= 1
            self.show_image()
            self.update_index_entry()
        else:
            print("Already at the first image")

    def show_next_image(self):
        if not hasattr(self, 'paired_files') or not self.paired_files:
            print("No images loaded")
            return
        if self.current_image_index < len(self.paired_files) - 1:
            self.current_image_index += 1
            self.show_image()
            self.update_index_entry()
        else:
            print("Already at the last image")

    def go_to_image_index(self):
        """Jump to the image at the index entered in the entry box."""
        try:
            idx = int(self.index_entry.get()) - 1  # User enters 1-based index
            if 0 <= idx < len(self.paired_files):
                self.current_image_index = idx
                self.show_image()
            else:
                self.status.config(text=self.languages[self.current_language]["index_out_of_range"].format(len(self.paired_files)))
        except ValueError:
            self.status.config(text=self.languages[self.current_language]["invalid_index"])
        self.index_entry.delete(0, tk.END)

    def update_index_entry(self):
        # Display 1-based index for the user
        self.index_entry.delete(0, tk.END)
        self.index_entry.insert(0, str(self.current_image_index + 1))

# Load directories and prepare the paired files

    # This function retrieves the parent directory of a given path
    def get_parent_dir(self, path):
        normalized_path = os.path.normpath(path)
        parent_dir = os.path.dirname(normalized_path)
        if parent_dir == normalized_path:
            return normalized_path
        return parent_dir


    # These functions load three directories, collect image files, and prepare the paired files for display
    def load_directories(self):
        # Clear previous selection state and canvas
        self.selection_rect = None
        self.rect_start = None
        self.rect_end = None
        if self.rect_id:
            self.canvas.delete(self.rect_id)
            self.rect_id = None
        self.canvas.delete("all")
        # Select three directories
        # Set initialdir to the IMAGES_SCANCROP folder in the script's root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        images_scancrop_dir = os.path.join(script_dir, "IMAGES_SCANCROP")
        directory1 = filedialog.askdirectory(title="Select first directory", initialdir=images_scancrop_dir)
        if not directory1:
            return
        directory2 = filedialog.askdirectory(title="Select second directory",initialdir=self.get_parent_dir(directory1))
        if not directory2:
            return
        directory3 = filedialog.askdirectory(title="Select third directory",initialdir=self.get_parent_dir(directory2))
        if not directory3:
            return

        # Collect and sort filenames from each directory
        files1 = sorted([f for f in os.listdir(directory1) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif'))])
        print("lenght of files1:", len(files1))
        files2 = sorted([f for f in os.listdir(directory2) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif'))])
        print("lenght of files2:", len(files2))
        files3 = sorted([f for f in os.listdir(directory3) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif'))])
        print("lenght of files3:", len(files3))

        # Check that all directories have the same number of files
        if len(files1) != len(files2) or len(files1) != len(files3):
            print("Error: Directories do not have the same number of image files")
            return

        # Create a list of file triplets
        self.paired_files = []
        for i in range(len(files1)):
            self.paired_files.append((
                os.path.join(directory1, files1[i]),
                os.path.join(directory2, files2[i]),
                os.path.join(directory3, files3[i])
            ))

        # Set directory paths and current directory
        self.directory_paths = {
            'dir1': directory1,
            'dir2': directory2,
            'dir3': directory3
        }
        self.current_image_index = 0
        self.current_directory = 'dir1'  # Default to first directory

        # For compatibility with any remaining code expecting image_files, we'll set it to the filenames from the first directory
        self.image_files = files1

        # Debug prints
        print(f"Number of paired files: {len(self.paired_files)}")
        print(f"Current image index: {self.current_image_index}")

        # Load the first image
        self.show_image()
    
    def try_auto_load_directories(self):
        """
        Looks in IMAGES_SCANCROP and checks if there are three directories,
        each containing the same number of image files with matching names.
        If so, loads them automatically as in load_directories.
        """
        script_dir = os.path.dirname(os.path.abspath(__file__))
        images_scancrop_dir = os.path.join(script_dir, "IMAGES_SCANCROP")
        if not os.path.exists(images_scancrop_dir):
            print("IMAGES_SCANCROP directory not found.")
            return

        # List all subdirectories in IMAGES_SCANCROP
        subdirs = [os.path.join(images_scancrop_dir, d) for d in os.listdir(images_scancrop_dir)
                if os.path.isdir(os.path.join(images_scancrop_dir, d))]
        if len(subdirs) != 3:
            print("IMAGES_SCANCROP does not contain exactly three subdirectories.")
            return

        # Collect and sort image filenames from each directory
        files = []
        for d in subdirs:
            img_files = sorted([f for f in os.listdir(d) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif'))])
            files.append(img_files)
            print(f"Found {len(img_files)} images in {d}")

        # Check that all directories have the same number of files and matching names
        if not len(files[0]) == len(files[1]) == len(files[2]):
            print("Directories do not have the same number of image files.")
            return

        # Create a list of file triplets
        self.paired_files = []
        for i in range(len(files[0])):
            self.paired_files.append((
                os.path.join(subdirs[0], files[0][i]),
                os.path.join(subdirs[1], files[1][i]),
                os.path.join(subdirs[2], files[2][i])
            ))

        # Set directory paths and current directory
        self.directory_paths = {
            'dir1': subdirs[0],
            'dir2': subdirs[1],
            'dir3': subdirs[2]
        }
        self.current_image_index = 0
        self.current_directory = 'dir1'
        self.image_files = files[0]

        print(f"Auto-loaded directories: {subdirs}")
        print(f"Number of paired files: {len(self.paired_files)}")
        print(f"Current image index: {self.current_image_index}")

        # Load the first image
        self.show_image()

# Set the current directory and show the image
    def set_directory(self, directory_key):
        if not hasattr(self, 'directory_paths') or directory_key not in self.directory_paths:
            print("Directory paths not loaded yet")
            return
        self.current_directory = directory_key
        self.show_image()


# Apply the selection rectangle to homologous images and save cropped images
    def apply_polygon_selection(self):
        """Apply the polygon selection, define selection_rect as bounding box, and crop."""
        if len(self.polygon_points) != 4:
            self.status.config(text=self.languages[self.current_language]["select_4_points"])
            return

        # Get the original image size and scale factors
        file_path = self.paired_files[self.current_image_index][0]
        original_img = Image.open(file_path)
        original_width, original_height = original_img.size
        displayed_width, displayed_height = self.displayed_width, self.displayed_height
        scale_factor_x = original_width / displayed_width
        scale_factor_y = original_height / displayed_height

        # Convert polygon points to original image coordinates
        scaled_polygon = [
            (int(x * scale_factor_x), int(y * scale_factor_y))
            for (x, y) in self.polygon_points
        ]
        self.polygon_sel = scaled_polygon

        # Compute bounding rectangle in original image coordinates
        xs = [pt[0] for pt in scaled_polygon]
        ys = [pt[1] for pt in scaled_polygon]
        x1, x2 = min(xs), max(xs)
        y1, y2 = min(ys), max(ys)
        self.selection_rect = (x1, y1, x2, y2)
        self.status.config(text=self.languages[self.current_language]["polygon_applied"].format(self.selection_rect))

        for marker_id in getattr(self, 'polygon_marker_ids', []):
            self.canvas.delete(marker_id)
        self.polygon_marker_ids = []
        if self.polygon_id:
            self.canvas.delete(self.polygon_id)
            self.polygon_id = None
    # --- Switch off polygon selection toggle ---
        if self.is_drawing_polygon:
            self.toggle_polygon_selection()

        self.apply_selection_to_homologous_images()

    def apply_selection_to_homologous_images(self):
        print("apply_selection_to_homologous_images called")

        if not all(hasattr(self, attr) for attr in ['paired_files', 'directory_paths', 'current_image_index']):
            print("Directories or paired files not loaded yet")
            return

        if not self.selection_rect:
            print("No selection rectangle defined")
            return

        if not self.paired_files:
            print("No paired files loaded")
            return

        if not (0 <= self.current_image_index < len(self.paired_files)):
            print(f"Invalid image index: {self.current_image_index}, length: {len(self.paired_files)}")
            return

        print(f"Current paired files index: {self.current_image_index}")
        print(f"Selection rectangle: {self.selection_rect}")

        x1, y1, x2, y2 = self.selection_rect

        for file_path in self.paired_files[self.current_image_index]:
            if os.path.exists(file_path):
                try:
                    img = Image.open(file_path).convert('RGB')
                    cropped_img = img.crop((int(x1), int(y1), int(x2), int(y2)))

                    dir_path = os.path.dirname(file_path)
                    output_dir = os.path.join(dir_path, 'cropped')
                    if not os.path.exists(output_dir):
                        os.makedirs(output_dir)

                    output_filename = os.path.basename(file_path)
                    output_path = os.path.join(output_dir, output_filename)
                    cropped_img.save(output_path)
                    print(f"Saved cropped image to {output_path}")

                    red, green, blue, alpha = self.cropped_image_to_matrices(output_path)
                    print(f"Channel matrices created for {output_path}")
                    
                    self.debug_print_matrices(red, green, blue, alpha)
                    print("Distinct elements in red:", np.unique(red))
                    print("numbers in self.classes_values_of_interest:", self.classes_values_of_interest)

                    # Check if the image is a segmented or height image
                    # The image is a segmented image if all channels contain classes of interest.
                    # The image is a height image if all channels are equal.
                    # If the image is a segmented image, save the segmented matrices.
                    # If the image is a height image, save the height matrices.
                                    
                    if self.find_segmented_pictures(red, green, blue, alpha) is not False:
                        redseg, greenseg, blueseg, alphaseg = self.find_segmented_pictures(red, green, blue, alpha)
                        print("The image is a segmented image (all channels contain classes of interest).")
                        print(f"Segmented pictures found for {output_path}")
                        #Save the path to the segmented picture to name the visualisation picture
                        picture_name=file_path
                    if self.find_heights_pictures(red, green, blue) is not False:
                        redheight = self.find_heights_pictures(red, green, blue)
                        print("The image is a height image (all channels are equal).")
                        print(f"height pictures found for {output_path}")
                  
                    
                except Exception as e:
                    print(f"Error processing {file_path}: {e}")
            else:
                print(f"File not found: {file_path}")

         # After cropping, reset polygon selection state
        self.polygon_sel = None
        self.polygon_points = []
        if self.polygon_id:
            self.canvas.delete(self.polygon_id)
            self.polygon_id = None
        self.reload_refgroup_and_update_classes()
        self.process_matrices(redseg, blueseg, alphaseg, picture_name, redheight)

    # Rafraîchir l'affichage pour montrer la nouvelle image de visualisation
        if hasattr(self, 'current_directory') and hasattr(self, 'paired_files') and hasattr(self, 'current_image_index'):
            dir_key = self.current_directory
            if dir_key == 'dir1':
                index_in_pair = 0
            elif dir_key == 'dir2':
                index_in_pair = 1
            elif dir_key == 'dir3':
                index_in_pair = 2
            else:
                return

            file_path = self.paired_files[self.current_image_index][index_in_pair]
            self.display_class_visualization()
            self.status.config(text=self.languages[self.current_language]["data_acquired"].format(os.path.basename(file_path)))

# Functions to handle data processing and CSV building
    def cropped_image_to_matrices(self, output_path):
        """Charge une image découpée et la transforme en matrices de canaux."""
        img = Image.open(output_path)
        img = img.convert('RGBA')  # Convertir toujours en RGBA pour avoir un canal alpha
        img_array = np.array(img)

        # Extraire les canaux
        red = img_array[:, :, 0]
        green = img_array[:, :, 1]
        blue = img_array[:, :, 2]
        alpha = img_array[:, :, 3]

        # If polygon selection is active, mask alpha outside polygon
        if self.polygon_sel and len(self.polygon_sel) == 4:
            from matplotlib.path import Path
            h, w = alpha.shape
            # Create a grid of coordinates
            yy, xx = np.mgrid[0:h, 0:w]
            coords = np.stack((xx.ravel(), yy.ravel()), axis=-1)
            # Polygon points relative to cropped image
            x0, y0, x1, y1 = self.selection_rect
            poly_rel = [(x - x0, y - y0) for (x, y) in self.polygon_sel]
            path = Path(poly_rel)
            mask = path.contains_points(coords).reshape(h, w)
            alpha[~mask] = 0
            alpha[mask] = 255
        print(f"Cropped image matrices created from {output_path}")
        return red, green, blue, alpha

    def debug_print_matrices(self, red, green, blue, alpha):
        print(f"red shape: {red.shape}, dtype: {red.dtype}")
        print(f"green shape: {green.shape}, dtype: {green.dtype}")
        print(f"blue shape: {blue.shape}, dtype: {blue.dtype}")
        if alpha is not None:
            print(f"alpha shape: {alpha.shape}, dtype: {alpha.dtype}")
        else:
            print("alpha is None")

        print("Sample elements from red:", red.ravel()[:5])
        print("Sample elements from green:", green.ravel()[:5])
        print("Sample elements from blue:", blue.ravel()[:5])
        if alpha is not None:
            print("Sample elements from alpha:", alpha.ravel()[:5])

    def process_matrices(self, red, blue, alpha, file_path, redheight):
        """
        Processes input matrices to compute and record pixel group statistics for specified classes of interest.
        Avoids errors when arrays are empty.
        """
        if self.classes_of_interest is None:
            print("classes_of_interest is not defined. Please define classes of interest first.")
            return
        
    # --- Update REFGROUP tracking here ---
        self.update_refgroups_tracking(file_path)

        self.class_columns = list(self.classes_of_interest.keys())
        prefixes = ["hauteur_", "std_dev_hauteur_", "min_hauteur_", "max_hauteur_"]
        self.class_columns.extend([prefix + item for item in self.class_columns for prefix in prefixes])
        print(f"self.class_columns: {self.class_columns}")

        # Only process if all values in red are in classes_values_of_interest
        valid_values = [element for sublist in self.classes_values_of_interest for element in sublist]
        if not np.all(np.isin(red, valid_values)):
            print("Not all values in 'red' are in classes_values_of_interest.")
            return

        list_pix_group = []
        list_group_heights = []
        alphamask = (alpha == 255)
        num_255 = np.sum(alphamask)
        Class_matrix = np.multiply(alphamask, red)
        self.save_RGB_visualisation(self.build_species_picture(Class_matrix, alpha, file_path), file_path)

        for k, l in zip(self.classes_values_of_interest, list(self.classes_of_interest.keys())):
            print(f"Processing class {l} with values {k}")
            mask = np.isin(Class_matrix, k) & alphamask
            heights = redheight[mask]

            # Helper: compute stat or NA if empty
            def stat_or_nan(func, arr):
                return round(func(arr), 3) if arr.size > 0 else "NA"

            if k == [0]:
                heights_without_top = self.remove_top_10_percent(heights)
                list_group_heights.append(stat_or_nan(np.mean, heights_without_top))
                list_group_heights.append(stat_or_nan(np.std, heights_without_top))
                list_group_heights.append(stat_or_nan(np.min, heights_without_top))
                list_group_heights.append(stat_or_nan(np.max, heights_without_top))
            else:
                heights_without_bottom = self.keep_top_1_percent(heights)
                list_group_heights.append(stat_or_nan(np.mean, heights_without_bottom))
                list_group_heights.append(stat_or_nan(np.std, heights_without_bottom))
                list_group_heights.append(stat_or_nan(np.min, heights_without_bottom))
                list_group_heights.append(stat_or_nan(np.max, heights_without_bottom))

            print(f"Height for class {k}: {list_group_heights[-4:]}")
            num_pix_group = np.sum(mask)
            print(f"Number of pixels in class {k}: {num_pix_group}")
            list_pix_group.append(num_pix_group)

        data_row = [os.path.basename(file_path), red.size, num_255] + list_pix_group + list_group_heights
        print(f"Data row prepared: {data_row}")
        self.CSV_building(data_row)
        print("Channel matrices generated successfully.")

    def find_heights_pictures(self, red, green, blue):
        """Verify if the image is the one containing the pixels corresponding to the heights. 
        The image correpsonding to heights is Gray but after cropping it is converted to RGB because of cropped_image_to_matrices.
        Different canal have then the same values. This function verifies if the values of the red, green and blue canals are the same."""
        if np.array_equal(red, green) and np.array_equal(red, blue):
           
            redheight = red
            return redheight
        else:
            return False

    def find_segmented_pictures(self, red, green, blue, alpha):
        """
        Finds the matrices of the segmented pictures and saves them as a set of matrices.
        Returns the matrices if all unique values in red are in the first category's dictionary keys.
        """
        # Get the first key of self.parameters
        first_key = list(self.parameters.keys())[0]
        print("first key:", first_key)
       # Get values associated to the keys, excluding "Canal1" and non-numeric values
        valid_values = set()
        for k, v in self.parameters[first_key].items():
            if k.lower().startswith("canal"):
                continue
            try:
                valid_values.add(int(v))
            except ValueError:
                continue
        print("valid values:", valid_values)
        unique_red = set(np.unique(red))

        if unique_red.issubset(valid_values):
            return red, green, blue, alpha
        else:
            print("The image does not contain the classes of interest.")
            self.status.config(text="The image does not contain the classes of interest. Check your groups of class.")
            return False
        
    def process_heights(self, redheight, mask):
        """Calculate the mean of heights in redheight where mask is True."""
        valid_heights = redheight[mask]
        return np.mean(valid_heights) if valid_heights.size > 0 else "NA"
   
    def std_heights(self, redheight, mask):
        """Calculate the standard deviation of heights in redheight where mask is True."""
        valid_heights = redheight[mask]
        return np.std(valid_heights) if valid_heights.size > 0 else "NA"
  
    def min_heights(self, redheight, mask):
        """Calculate the min of heights in redheight where mask is True."""
        valid_heights = redheight[mask]
        return np.min(valid_heights) if valid_heights.size > 0 else "NA"
 
    def max_heights(self, redheight, mask):
        """Calculate the max of heights in redheight where mask is True."""
        valid_heights = redheight[mask]
        return np.max(valid_heights) if valid_heights.size > 0 else "NA"        
    
    def CSV_building(self, data_row=None):
        """
        Prepares a CSV file for saving cropped image info and writes a new row into it.
        If the image name already exists as the first element in a row, replaces that row instead of appending.
        """
        # Find ScanCrop root directory (inlined logic)
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:  # reached root of filesystem
                break
            current_dir = parent_dir

        if root_dir:
            output_dir = os.path.join(root_dir, "output")
            try:
                if not os.path.exists(output_dir):
                    os.makedirs(output_dir)
                    print(f"Created output directory at: {output_dir}")
            except OSError as e:
                print(f"Error creating output directory: {str(e)}")
                output_dir = root_dir
            csv_path = os.path.join(output_dir, "cropped_info.csv")
        else:
            root_dir = getattr(self, 'root_directory', os.getcwd())
            csv_path = os.path.join(root_dir, "cropped_info.csv")
            print("Warning: ScanCrop root directory not found. Using fallback directory for CSV.")

        header = ["image_name", "tot_number_of_pixels", "number_of_valid_pixels"] + self.class_columns

        # Read existing rows if file exists
        rows = []
        found = False
        if os.path.exists(csv_path):
            with open(csv_path, 'r', newline='', encoding="utf-8") as f:
                reader = list(csv.reader(f))
                if reader:
                    # Check if header is present
                    if reader[0] == header:
                        rows = reader
                    else:
                        rows = [header] + reader
                else:
                    rows = [header]
        else:
            rows = [header]

        # Replace row if image_name exists, else append
        if data_row is not None and len(data_row) > 0:
            image_name = data_row[0]
            for i, row in enumerate(rows[1:], start=1):  # skip header
                if row and row[0] == image_name:
                    rows[i] = data_row
                    found = True
                    print(f"Replaced existing row for image: {image_name}")
                    break
            if not found:
                rows.append(data_row)
                print(f"Added new row for image: {image_name}")

        # Write all rows back to the CSV
        with open(csv_path, 'w', newline='', encoding="utf-8") as csv_file:
            csv_writer = csv.writer(csv_file)
            for row in rows:
                csv_writer.writerow(row)
            print(f"CSV file updated at {csv_path}")

        # After writing, refresh the CSV table if the tab is present
        if hasattr(self, 'show_csv_table'):
            self.show_csv_table()

    def reassort_cropped_info(self):
        """
        Reassort the cropped_info.csv file by alphanumerical order of the first column (image_name).
        The header remains at the top.
        """
        # Find CSV path
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            csv_path = os.path.join(root_dir, "output", "cropped_info.csv")
        else:
            csv_path = os.path.join(script_dir, "cropped_info.csv")

        if not os.path.exists(csv_path):
            messagebox.showerror("Reassort Error", "cropped_info.csv not found.")
            return

        try:
            with open(csv_path, 'r', newline='', encoding="utf-8") as f:
                reader = list(csv.reader(f))
                if not reader:
                    messagebox.showinfo("Reassort", "CSV file is empty.")
                    return
                header = reader[0]
                rows = reader[1:]
                # Sort rows by the first column (image_name)
                rows_sorted = sorted(rows, key=lambda row: row[0] if row else "")
            with open(csv_path, 'w', newline='', encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(header)
                writer.writerows(rows_sorted)
            messagebox.showinfo("Reassort", "CSV file reassorted by image name.")
            self.show_csv_table()
        except Exception as e:
            messagebox.showerror("Reassort Error", f"Failed to reassort: {e}")

    def on_not_acquired(self):
        # Get the current triplet of file paths
        triplet = self.paired_files[self.current_image_index]
        segmented_picture_name = None

        # Try each image in the triplet to find the segmented one
        for file_path in triplet:
            cropped_dir = os.path.join(os.path.dirname(file_path), 'cropped')
            cropped_path = os.path.join(cropped_dir, os.path.basename(file_path))
            if not os.path.exists(cropped_path):
                continue  # Skip if cropped image does not exist

            red, green, blue, alpha = self.cropped_image_to_matrices(cropped_path)
            if self.find_segmented_pictures(red, green, blue, alpha) is not False:
                segmented_picture_name = os.path.basename(file_path)
                break

        if segmented_picture_name is None:
            self.status.config(text=self.languages[self.current_language]["no_segmented_image"])
            return

        # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            csv_path = os.path.join(root_dir, "output", "cropped_info.csv")
        else:
            csv_path = os.path.join(script_dir, "cropped_info.csv")

        # Read and update the CSV
        found = False
        rows = []
        try:
            with open(csv_path, 'r', newline='', encoding="utf-8") as f:
                reader = list(csv.reader(f))
                header = reader[0] if reader else []
                for row in reader:
                    if row and row[0] == segmented_picture_name:
                        found = True
                        row[1:] = ["NA"] * (len(row) - 1)
                    rows.append(row)
            if not found:
                raise ValueError("The picture has not been processed yet")
            # Write back the updated rows
            with open(csv_path, 'w', newline='', encoding="utf-8") as f:
                writer = csv.writer(f)
                for row in rows:
                    writer.writerow(row)
            self.status.config(text=self.languages[self.current_language]["marked_not_acquired"].format(segmented_picture_name))
         # Refresh CSV table after modification
            if hasattr(self, 'show_csv_table'):
                self.show_csv_table()
        except ValueError as ve:
            self.status.config(text=self.languages[self.current_language]["picture_not_processed"])
            print(self.languages[self.current_language]["picture_not_processed"])
        except Exception as e:
            self.status.config(text=self.languages[self.current_language]["error_updating_csv"].format(str(e)))
            print(self.languages[self.current_language]["error_updating_csv"].format(str(e)))

    def build_species_picture(self, matrix, alpha, file_path):
        """
        Generate an RGB image from a matrix of class values.
        Each class is assigned a distinct color, and unclassified pixels are black.

        Args:
            matrix: A 2D numpy array or list of lists where each element is a class value.

        Returns:
            A numpy array of shape (rows, cols, 3) representing the RGB image.
        """
        # Convert matrix to numpy array if it isn't already
        if not isinstance(matrix, np.ndarray):
            matrix = np.array(matrix)

        # Define a set of distinct colors
        default_colors = [
            (255, 0, 0),    # Red
            (0, 255, 0),    # Green
            (0, 0, 255),    # Blue
            (255, 255, 0),  # Yellow
            (255, 0, 255),  # Magenta
            (0, 255, 255),  # Cyan
            (255, 128, 0),  # Orange
            (128, 0, 255),  # Purple
            (0, 255, 128),  # Greenish
            (255, 0, 128),  # Pinkish
            (128, 255, 0),  # Light Green
            (0, 128, 255),  # Light Blue
            (255, 128, 128),  # Light Red
            (128, 128, 255),  # Very Light Blue
            (255, 128, 255),  # Light Magenta
            (128, 255, 255),  # Light Cyan
                        ]

        # Determine the number of classes
        num_classes = len(self.classes_values_of_interest)

        # Assign colors to classes, cycling through default_colors if needed
        class_colors = []
        for i in range(num_classes):
            color_idx = i % len(default_colors)
            class_colors.append(default_colors[color_idx])

        # Create a dictionary to map values to class indices
        value_to_class = {}
        for class_idx, class_values in enumerate(self.classes_values_of_interest):
            for value in class_values:
                value_to_class[value] = class_idx

        # Get the dimensions of the matrix
        if matrix.ndim == 0:
            rows, cols = 1, 1
        else:
            rows, cols = matrix.shape

        # Initialize the RGB image
        rgb_image = np.zeros((rows, cols, 3), dtype=np.uint8)

        # If there are no classes, return all black image
        if num_classes == 0:
            return rgb_image

        # Create a class map initialized to -1 (no class)
        class_map = np.full(matrix.shape, -1, dtype=int)

        # Populate the class map
        for value, class_idx in value_to_class.items():
            class_map[matrix == value] = class_idx

        # Assign colors based on class_map
        for class_idx in range(num_classes):
            mask = (class_map == class_idx)
            color = np.array(class_colors[class_idx], dtype=np.uint8)
            rgb_image[mask] = color
         # Mask out pixels outside the polygon (alpha != 255)
        if alpha is not None:
            rgb_image[alpha != 255] = (0, 0, 0)
        return rgb_image

    def save_RGB_visualisation(self, rgb_image, file_path):
        """
        Save an RGB visualization image to the Class_visualisation directory and display it.

        Args:
            rgb_image: A numpy array representing the RGB image to save.
            file_path: The path of the original file, used to generate the output filename.
        """
        # Since the script is in the ScanCrop folder, the root directory is the script directory
        root_dir = os.path.dirname(os.path.abspath(__file__))

        # Create the path to the Class_visualisation directory
        class_vis_dir = os.path.join(root_dir, "output", "Class_visualisation")

        try:
            # Create the directory structure if it doesn't exist
            if not os.path.exists(class_vis_dir):
                os.makedirs(class_vis_dir)
                print(f"Created directory structure at: {class_vis_dir}")
        except OSError as e:
            print(f"Error creating directory structure: {str(e)}")
            # Fallback to output directory if Class_visualisation can't be created
            class_vis_dir = os.path.join(root_dir, "output")
            if not os.path.exists(class_vis_dir):
                os.makedirs(class_vis_dir)
                print(f"Created fallback directory at: {class_vis_dir}")

        # Extract the basename of the file_path (without extension)
        base_name = os.path.splitext(os.path.basename(file_path))[0]

        # Create the output filename
        output_filename = f"{base_name}_class_visualisation.png"
        output_path = os.path.join(class_vis_dir, output_filename)

        # Save the RGB image using PIL
        try:
            from PIL import Image
            # Convert the numpy array to a PIL Image
            # Ensure the data type is correct (uint8 for RGB images)
            if rgb_image.dtype != np.uint8:
                rgb_image = rgb_image.astype(np.uint8)

            # Check if the image is in the correct shape and format
            if rgb_image.ndim == 3 and rgb_image.shape[2] == 3:
                img = Image.fromarray(rgb_image, 'RGB')
                # overwrite by default the existing file if it exists
                img.save(output_path)
                print(f"Successfully saved visualization image to: {output_path}")
            else:
                raise ValueError("Invalid image shape or format for RGB image")
        except ImportError:
            print("Error: PIL is not available to save the image.")
        except Exception as e:
            print(f"Error saving visualization image with PIL: {str(e)}")

        # Call the show_visualisation function if it exists
        if hasattr(self, 'display_class_visualization'):
            try:
                self.display_class_visualization()
            except Exception as e:
                print(f"Error displaying visualization: {str(e)}")
        else:
            print("Warning: display_class_visualization method not found. Only saving the image.")


# Pixel information reference management

    def edit_reference(self):
        editor_window = tk.Toplevel(self.root)
        editor_window.title("Edit References")
        editor_window.geometry("600x400")

        self.temp_params = {k: v.copy() for k, v in self.parameters.items()}
        self.entries_history = {}
        self.counters = {}

        notebook = ttk.Notebook(editor_window)
        notebook.pack(fill=tk.BOTH, expand=True)

        for category in self.temp_params.keys():
            self.create_category_tab(notebook, category)

        button_frame = tk.Frame(editor_window)
        button_frame.pack(fill=tk.X, pady=10)

        tk.Button(button_frame, text=self.languages[self.current_language]["save"], command=self.save_changes).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text=self.languages[self.current_language]["cancel"], command=editor_window.destroy).pack(side=tk.LEFT, padx=5)

    def save_changes(self):
        self.parameters = self.temp_params.copy()
        save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "REFERENCE.json")
        try:
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(self.parameters, f, ensure_ascii=False, indent=4)
            self.status.config(text=self.languages[self.current_language]["parameters_saved"].format(save_path))
            print(self.languages[self.current_language]["reference_saved"])
        except Exception as e:
            messagebox.showerror("Error", f"Error saving file: {str(e)}")

    def refresh_listbox(self, listbox, category):
        listbox.delete(0, tk.END)
        for class_name, value in self.temp_params[category].items():
            listbox.insert(tk.END, f"{class_name}: {value}")

    def add_class(self, event, category, class_entry, value_entry, listbox):
        class_name = class_entry.get().strip()
        value = value_entry.get().strip()

        if not class_name:
            return

        if class_name.upper() == "RETOUR" or class_name.upper() == "SUPPRESS":
            if self.entries_history[category]:
                last_entry = self.entries_history[category].pop()
                del self.temp_params[category][last_entry]
                self.counters[category] = max([int(v) for v in self.temp_params[category].values() if v.isdigit()], default=-1) + 1 if self.temp_params[category] else 0
                self.refresh_listbox(listbox, category)
            return


        if not value:
            value = str(self.counters[category])
            self.counters[category] += 1

        self.temp_params[category][class_name] = value
        self.entries_history[category].append(class_name)
        self.refresh_listbox(listbox, category)
        class_entry.delete(0, tk.END)
        value_entry.delete(0, tk.END)

    def create_category_tab(self, notebook, category):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=category)

        listbox = tk.Listbox(frame)
        listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        input_frame = tk.Frame(frame)
        input_frame.pack(fill=tk.X, pady=5)

        tk.Label(input_frame, text=self.languages[self.current_language]["class_name"]).pack(side=tk.LEFT)
        class_entry = tk.Entry(input_frame)
        class_entry.pack(side=tk.LEFT, padx=5)

        tk.Label(input_frame, text=self.languages[self.current_language]["value"]).pack(side=tk.LEFT)
        value_entry = tk.Entry(input_frame, width=5)
        value_entry.pack(side=tk.LEFT, padx=5)

        self.entries_history[category] = []
        self.counters[category] = 0

        add_btn = tk.Button(input_frame, text=self.languages[self.current_language]["add"], command=lambda: self.add_class(None, category, class_entry, value_entry, listbox))
        add_btn.pack(side=tk.LEFT, padx=5)

        class_entry.bind('<Return>', lambda e: self.add_class(e, category, class_entry, value_entry, listbox))

        instructions = self.languages[self.current_language]["instructions"]
        if category.lower() == "plant_species":
            instructions += "\nExample: Blé, Luzerne, Maïs, etc."
        elif category.lower() == "item":
            instructions += "\nExample: Sol, Végétation, etc."
        elif category.lower() == "colorimetry":
            instructions += "\nExample: Rouge, Vert, Bleu, etc."

        tk.Label(frame, text=instructions).pack(anchor=tk.W, padx=5, pady=5)

        if self.parameters.get(category):
            for class_name, value in self.parameters[category].items():
                self.temp_params[category][class_name] = value
                self.entries_history[category].append(class_name)

            self.counters[category] = max([int(v) for v in self.temp_params[category].values() if v.isdigit()], default=-1) + 1 if self.temp_params[category] else 0
            self.refresh_listbox(listbox, category)
        else:
            self.temp_params[category]["Default"] = "0"
            self.entries_history[category].append("Default")
            self.counters[category] = 1
            self.refresh_listbox(listbox, category)

    def load_reference(self):
        """Load a JSON reference file and copy to root as REFERENCE.json if needed."""
        # Find ScanCrop root directory (inlined logic)
        # Set script_dir to the path to the json folder (ScanCrop/json)
        script_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "json")
        root_dir = None
        current_dir = script_dir
        while True:
            # Check if current directory is named 'ScanCrop'
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:  # reached root of filesystem
                break
            current_dir = parent_dir

        if root_dir:
            json_path = os.path.join(root_dir, "json", "REFERENCE.json")
        else:
            # Fallback to script directory if ScanCrop root not found
            json_path = os.path.join(script_dir, "REFERENCE.json")
        # If no file was selected, use the default REFERENCE.json in the json folder
        file_path = filedialog.askopenfilename(
            title="Select JSON file",
            filetypes=(("JSON files", "*.json"), ("All files", "*.*")),
            initialdir=os.path.join(root_dir if root_dir else script_dir, "json")
        ) or json_path
        
        if not os.path.exists(file_path):
            self.status.config(text=self.languages[self.current_language]["no_file_selected"].format("REFERENCE.json"))
            return
        try:
            # Open
            with open(file_path, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                print(f"Loaded JSON from {file_path}")
            # Validate the JSON structure
            if not (isinstance(loaded, dict) and
                    set(loaded.keys()) == set(self.parameters.keys()) and
                    all(isinstance(loaded[k], dict) for k in loaded)):
                self.status.config(text=self.languages[self.current_language]["invalid_json_structure"])
                return
            # Update parameters
            self.parameters = loaded
            script_dir = os.path.dirname(os.path.abspath(__file__))
            dest_path = os.path.join(script_dir, "REFERENCE.json")
            # Skip copy if source and destination are the same
            if os.path.abspath(file_path) == os.path.abspath(dest_path):
                print("Source and destination are the same. No copy needed.")
                self.status.config(text=self.languages[self.current_language]["loaded_reference"].format(file_path))
                # Call load_refgroup with a delay to ensure everything is closed
                self.root.after(100, self.load_refgroup)  # Schedule after 100ms
                return
            # File copy with retry logic
            max_retries = 3
            retry_delay = 0.5  # seconds
            for attempt in range(max_retries):
                try:
                    # Make a temporary copy first
                    temp_path = os.path.join(script_dir, "REFERENCE_temp.json")
                    # Remove temp file if it exists (from previous attempts)
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
                    # Copy to temp file
                    shutil.copy2(file_path, temp_path)
                    # Remove the destination file if it exists
                    if os.path.exists(dest_path):
                        os.remove(dest_path)
                    # Rename temp file to destination
                    os.rename(temp_path, dest_path)
                    print(f"Successfully copied file to {dest_path}")
                    break
                except PermissionError as e:
                    if attempt == max_retries - 1:  # Last attempt failed
                        print(f"Failed to copy file after {max_retries} attempts: {str(e)}")
                        # Continue with the loaded data even if copy failed
                        break
                    print(f"Attempt {attempt + 1} failed. Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                except Exception as e:
                    print(f"Unexpected error during copy operation: {str(e)}")
                    break
            self.status.config(text=self.languages[self.current_language]["loaded_reference"].format(file_path))
            # Use root.after to ensure this runs after all file operations are complete
            self.root.after(100, self.load_refgroup)
        except Exception as e:
            self.status.config(text=self.languages[self.current_language]["error_loading_file"].format(str(e)))
            print(f"Error loading file: {str(e)}")
            # Still try to load REFGROUP.json even if there was an error with REFERENCE.json
            self.root.after(100, self.load_refgroup)

    def load_refgroup(self):
        """Search for REFGROUP.json in the root/json folder and load its content into self.classes_values_of_interest."""
        # Find ScanCrop root directory (inlined logic)
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            # Check if current directory is named 'ScanCrop'
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:  # reached root of filesystem
                break
            current_dir = parent_dir

        if root_dir:
            refgroup_path = os.path.join(root_dir, "json", "REFGROUP.json")
        else:
            # Fallback to script directory if ScanCrop root not found
            refgroup_path = os.path.join(script_dir, "REFGROUP.json")

        if os.path.exists(refgroup_path):
            try:
                with open(refgroup_path, 'r', encoding='utf-8') as f:
                    refgroup_data = json.load(f)
                    # Ensure refgroup_data is a dictionary as expected elsewhere
                    if isinstance(refgroup_data, dict):
                        self.classes_of_interest = refgroup_data
                        print("REFGROUP.json loaded successfully.")
                        print(f"Classes of interest defined: {self.classes_of_interest}")
                        print("classes_of_interest keys: ", self.classes_of_interest.keys())
                        self.classes_values_of_interest = []
                        for group_classes in self.classes_of_interest.values():
                            group_values = []
                            for key in group_classes:
                                for cat in self.parameters:
                                    if key in self.parameters[cat]:
                                        group_values.append(int(self.parameters[cat][key]))
                                        print(f"Found value for {key} in category {cat}: {self.parameters[cat][key]}")
                                        break
                            self.classes_values_of_interest.append(group_values)
                            print(f"Classes values of interest defined: {self.classes_values_of_interest}")
                    else:
                        print("Invalid structure: REFGROUP.json must be a dictionary.")
            except Exception as e:
                print(f"Error loading REFGROUP.json: {str(e)}")
        else:
            print("REFGROUP.json not found in root/json folder.")
  
    def try_load_reference_json(self):
        """
        Tries to find and load REFERENCE.json from the json path (ScanCrop/json/REFERENCE.json).
        If found and valid, updates self.parameters and calls load_refgroup.
        """
        # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            json_path = os.path.join(root_dir, "json", "REFERENCE.json")
        else:
            json_path = os.path.join(script_dir, "json", "REFERENCE.json")

        if os.path.exists(json_path):
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    print(f"Automatically loaded REFERENCE.json from {json_path}")
                # Validate the JSON structure
                if not (isinstance(loaded, dict) and
                        set(loaded.keys()) == set(self.parameters.keys()) and
                        all(isinstance(loaded[k], dict) for k in loaded)):
                    print("Invalid JSON structure in REFERENCE.json. Expected specific keys with dict values.")
                    return
                self.parameters = loaded
                # Load class groups as well
                self.load_refgroup()
            except Exception as e:
                print(f"Error loading REFERENCE.json: {e}")
        else:
            print(f"REFERENCE.json not found at {json_path}")

    def load_ref_group(self):
        """Load REFGROUP.json for legend display"""
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            json_dir = os.path.join(script_dir, "json")
            ref_group_path = os.path.join(json_dir, "REFGROUP.json")

            if not os.path.exists(ref_group_path):
                print(f"Warning: REFGROUP.json not found at {ref_group_path}")
                return

            # Open the file with explicit UTF-8 encoding
            with open(ref_group_path, 'r', encoding='utf-8') as file:
                self.ref_group_data = json.load(file)

            print(f"Loaded class group data: {self.ref_group_data}")

        except Exception as e:
            print(f"Error loading REFGROUP.json: {e}")
            self.ref_group_data = {}

    def define_classes_of_interest(self):

        #Destroy any existing window to avoid multiple instances
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Toplevel) and widget.title() == "Define Classes of Interest":
                widget.destroy()
        print(f"loaded icons - plus: {self.plus_icon}, trash: {self.trash_icon}")
        # Load Canal1 classes
        canal1_dict = None
        for cat, d in self.parameters.items():
            if "Canal1" in d:
                canal1_dict = d
                break
        if canal1_dict is None:
            messagebox.showerror("Error", "No dictionary contains 'Canal1'.")
            return
        all_classes = sorted([k for k in canal1_dict.keys() if k != "Canal1"])

                # Load groups from REFGROUP.json
                # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            refgroup_path = os.path.join(root_dir, "json", "REFGROUP.json")
        else:
            # Fallback to script directory if ScanCrop root not found
            refgroup_path = os.path.join(script_dir, "REFGROUP.json")

        if os.path.exists(refgroup_path):
            with open(refgroup_path, "r", encoding="utf-8") as f:
                groups_data = json.load(f)
        else:
            groups_data = {}

        # Main window
        window = tk.Toplevel(self.root)
        window.title("Define Classes of Interest")
        window.geometry("950x650")
        window.resizable(True, True)
        style = ttk.Style(window)
        style.theme_use('clam')

        # Instructions
        instr = ttk.Label(window, text=self.languages[self.current_language]["edit_class_groups"],
                        font=('Arial', 12), foreground="#333")
        instr.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        # Frame for all classes
        all_classes_frame = ttk.LabelFrame(window, text=self.languages[self.current_language]["all_the_classes"], padding=10)
        all_classes_frame.grid(row=1, column=0, sticky="ns", padx=10, pady=10)
        all_classes_listbox = tk.Listbox(all_classes_frame, selectmode=tk.MULTIPLE, width=28, font=('Arial', 11))
        for cls in all_classes:
            all_classes_listbox.insert(tk.END, cls)
        all_classes_listbox.pack(fill=tk.BOTH, expand=True)

        # Frame for groups
        groups_frame = ttk.LabelFrame(window, text=self.languages[self.current_language]["groups_of_classes"], padding=10)
        groups_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=10, ipadx=200)
        groups_frame.grid_columnconfigure(0, weight=1)

        # Status bar
        status_var = tk.StringVar(value="")
        status_bar = ttk.Label(window, textvariable=status_var, relief=tk.SUNKEN, anchor=tk.W, font=('Arial', 10))
        status_bar.grid(row=3, column=0, columnspan=2, sticky="ew", padx=2, pady=2)

        # Display each group with "+" and trash icons
        for i, (group_name, group_classes) in enumerate(groups_data.items()):
            group_row = tk.Frame(groups_frame, bg="#f8f8ff")
            group_row.pack(fill=tk.X, padx=2, pady=3)
            group_label = ttk.Label(group_row, text=group_name, font=('Arial', 11, 'bold'), background="#f8f8ff")
            group_label.pack(side=tk.LEFT, padx=5)
            group_listbox = tk.Listbox(group_row, selectmode=tk.MULTIPLE, width=25, height=min(6, len(group_classes)), font=('Arial', 10), bg="#f0f0f0")
            for cls in group_classes:
                group_listbox.insert(tk.END, cls)
            group_listbox.pack(side=tk.LEFT, padx=5)
            # "+" icon
            plus_btn = tk.Button(group_row, image=self.plus_icon if self.plus_icon else None, text="" if self.plus_icon else "+",
                     command=lambda g=group_name: self.edit_group_classes(window, g, all_classes, groups_data))
            plus_btn.pack(side=tk.LEFT, padx=2)
            plus_btn.image = self.plus_icon
            if Hovertip: Hovertip(plus_btn, self.languages[self.current_language]["edit_group_classes"])
            print("Plus button image:", plus_btn.image)
            # Trash icon
            trash_btn = tk.Button(group_row, image=self.trash_icon if self.trash_icon else None, text="" if self.trash_icon else "🗑",
                      command=lambda g=group_name: self.confirm_delete_group(window, g, groups_data))
            trash_btn.pack(side=tk.LEFT, padx=2)
            trash_btn.image = self.trash_icon
            if Hovertip: Hovertip(trash_btn, self.languages[self.current_language]["delete_group"])
            print("Trash button image:", trash_btn.image)
            # Highlight on hover
            def on_enter(e, row=group_row): row.config(bg="#e6f7ff")
            def on_leave(e, row=group_row): row.config(bg="#f8f8ff")
            group_row.bind("<Enter>", on_enter)
            group_row.bind("<Leave>", on_leave)

        # Button to group remaining classes
        group_remaining_btn = ttk.Button(window, text=self.languages[self.current_language]["group_remaining_classes"],
            command=lambda: self.group_remaining_classes(all_classes_listbox, all_classes, status_var))
        group_remaining_btn.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        if Hovertip: Hovertip(group_remaining_btn, self.languages[self.current_language]["group_remaining_classes_tooltip"])

        # Button to create a new group
        new_group_btn = ttk.Button(window, text=self.languages[self.current_language]["new_group"],
            command=lambda: self.create_new_group(window, all_classes, groups_data))
        new_group_btn.grid(row=2, column=1, sticky="ew", padx=10, pady=5)
        if Hovertip: Hovertip(new_group_btn, self.languages[self.current_language]["new_group_tooltip"])

        # Make groups_frame expandable
        window.grid_rowconfigure(1, weight=1)
        window.grid_columnconfigure(1, weight=1)
    # Edit group classes
    def edit_group_classes(self, parent_window, group_name, all_classes, groups_data):
        edit_window = tk.Toplevel(parent_window)
        edit_window.title(f"Select classes in '{group_name}'")
        edit_window.geometry("400x600")
        edit_window.resizable(True, True)

        tk.Label(edit_window, text=self.languages[self.current_language]["select_classes"].format(group_name=group_name), font=('Arial', 12, 'bold')).pack(pady=10)
        listbox = tk.Listbox(edit_window, selectmode=tk.MULTIPLE, width=30, height=20, font=('Arial', 11))
        listbox.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        print(f"All classes: {all_classes}")
        class_to_index = {cls: idx for idx, cls in enumerate(all_classes)}
        for cls in all_classes:
            listbox.insert(tk.END, cls)
        for cls in groups_data[group_name]:
            if cls in class_to_index:
                listbox.selection_set(class_to_index[cls])
        tk.Label(edit_window, text=self.languages[self.current_language]["select_unselect_classes"], fg="blue").pack(pady=5)

        def confirm():
            selected_indices = listbox.curselection()
            selected_classes = [all_classes[i] for i in selected_indices]
            # Remove selected classes from other groups
            for g, cls_list in groups_data.items():
                if g != group_name:
                    groups_data[g] = [c for c in cls_list if c not in selected_classes]
            groups_data[group_name] = selected_classes
            # Find ScanCrop root directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            root_dir = None
            current_dir = script_dir
            while True:
                if os.path.basename(current_dir) == "ScanCrop":
                    root_dir = current_dir
                    break
                parent_dir = os.path.dirname(current_dir)
                if parent_dir == current_dir:
                    break
                current_dir = parent_dir

            if root_dir:
                refgroup_path = os.path.join(root_dir, "json", "REFGROUP.json")
            else:
                # Fallback to script directory if ScanCrop root not found
                refgroup_path = os.path.join(script_dir, "REFGROUP.json")
            with open(refgroup_path, 'w', encoding='utf-8') as f:
                json.dump(groups_data, f, ensure_ascii=False, indent=4)
                self.reload_refgroup_and_update_classes()
            edit_window.destroy()
            self.define_classes_of_interest()
        def cancel():
            edit_window.destroy()

        btn_frame = tk.Frame(edit_window)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text=self.languages[self.current_language]["confirm"], command=confirm).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text=self.languages[self.current_language]["cancel"], command=cancel).pack(side=tk.LEFT, padx=10)
        edit_window.bind('<Return>', lambda e: confirm())
        edit_window.bind('<Escape>', lambda e: cancel())
       
    def confirm_delete_group(self, parent_window, group_name, groups_data):
        answer = messagebox.askyesno("Delete Group", f"Are you sure you want to delete the group '{group_name}'?")
        if answer:
            if group_name in groups_data:
                del groups_data[group_name]
                script_dir = os.path.dirname(os.path.abspath(__file__))
                # Find ScanCrop root directory
                root_dir = None
                current_dir = script_dir
                while True:
                    if os.path.basename(current_dir) == "ScanCrop":
                        root_dir = current_dir
                        break
                    parent_dir = os.path.dirname(current_dir)
                    if parent_dir == current_dir:
                        break
                    current_dir = parent_dir

                if root_dir:
                    refgroup_path = os.path.join(root_dir, "json", "REFGROUP.json")
                else:
                    # Fallback to script directory if ScanCrop root not found
                    refgroup_path = os.path.join(script_dir, "REFGROUP.json")
                with open(refgroup_path, 'w', encoding='utf-8') as f:
                    json.dump(groups_data, f, ensure_ascii=False, indent=4)
                    self.reload_refgroup_and_update_classes()
            parent_window.destroy()
        self.define_classes_of_interest()

    def create_new_group(self, parent_window, all_classes, groups_data):
        group_name = simpledialog.askstring("New Group", "Enter a name for the new group:")
        if not group_name:
            return
        if group_name in groups_data:
            messagebox.showerror("Error", f"A group with the name '{group_name}' already exists.")
            return
        edit_window = tk.Toplevel(parent_window)
        edit_window.title(f"Select classes in '{group_name}'")
        edit_window.geometry("400x500")
        edit_window.resizable(True, True)
        tk.Label(edit_window, text=self.languages[self.current_language]["select_classes"].format(group_name=group_name), font=('Arial', 12, 'bold')).pack(pady=10)
        listbox = tk.Listbox(edit_window, selectmode=tk.MULTIPLE, width=30, height=20, font=('Arial', 11))
        listbox.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        for cls in all_classes:
            listbox.insert(tk.END, cls)
        tk.Label(edit_window, text=self.languages[self.current_language]["select_unselect_classes"], fg="blue").pack(pady=5)

        def confirm():
            selected_indices = listbox.curselection()
            selected_classes = [all_classes[i] for i in selected_indices]
            for g, cls_list in groups_data.items():
                groups_data[g] = [c for c in cls_list if c not in selected_classes]
            groups_data[group_name] = selected_classes
            # Find ScanCrop root directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            root_dir = None
            current_dir = script_dir
            while True:
                if os.path.basename(current_dir) == "ScanCrop":
                    root_dir = current_dir
                    break
                parent_dir = os.path.dirname(current_dir)
                if parent_dir == current_dir:
                    break
                current_dir = parent_dir

            if root_dir:
                refgroup_path = os.path.join(root_dir, "json", "REFGROUP.json")
            else:
                # Fallback to script directory if ScanCrop root not found
                refgroup_path = os.path.join(script_dir, "REFGROUP.json")
            with open(refgroup_path, 'w', encoding='utf-8') as f:
                json.dump(groups_data, f, ensure_ascii=False, indent=4)
                self.reload_refgroup_and_update_classes()
            messagebox.showinfo("Success", f"Group '{group_name}' saved successfully.")
            edit_window.destroy()
            # Instead of destroying the parent window, refresh the UI to show changes
            parent_window.destroy()
            self.define_classes_of_interest()
        def cancel():
            edit_window.destroy()

        btn_frame = tk.Frame(edit_window)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text=self.languages[self.current_language]["confirm"], command=confirm).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text=self.languages[self.current_language]["cancel"], command=cancel).pack(side=tk.LEFT, padx=10)
        edit_window.bind('<Return>', lambda e: confirm())
        edit_window.bind('<Escape>', lambda e: cancel())

    def group_remaining_classes(self, all_classes_listbox, all_classes, status_var):
        # Find all grouped classes
        # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            refgroup_path = os.path.join(root_dir, "json", "REFGROUP.json")
        else:
            # Fallback to script directory if ScanCrop root not found
            refgroup_path = os.path.join(script_dir, "REFGROUP.json")
        if os.path.exists(refgroup_path):
            with open(refgroup_path, "r", encoding="utf-8") as f:
                groups_data = json.load(f)
        else:
            groups_data = {}
        grouped = set()
        for group in groups_data.values():
            grouped.update(group)
        remaining = [cls for cls in all_classes if cls not in grouped]
        if remaining:
            group_name = simpledialog.askstring("Group Name", "Enter a name for the remaining classes group:")
            if group_name:
                if group_name in groups_data:
                    messagebox.showerror("Error", f"A group with the name '{group_name}' already exists.")
                else:
                    groups_data[group_name] = remaining
                    with open(refgroup_path, 'w', encoding='utf-8') as f:
                        json.dump(groups_data, f, ensure_ascii=False, indent=4)
                        self.reload_refgroup_and_update_classes()
                    status_var.set(f"Grouped remaining classes into '{group_name}'.")
                    self.define_classes_of_interest()
        else:
            status_var.set("No remaining classes to group.")

    def remove_top_10_percent(self, data):
        """
        Removes the top 10% of highest values from an unsorted list.
        Parameters:
        data (array-like): Array of numerical values (unsorted).
        Returns:
        array-like: A new array with the top 10% highest values removed.
            If the input array is empty, returns an empty array.
        """
        if len(data) == 0:  # Correct way to check if a NumPy array is empty
            return np.array([])  # Return an empty NumPy array
        sorted_data = np.sort(data)  # Ensure data is treated as a NumPy array
        n = len(sorted_data)
        num_to_remove = int(round(0.1 * n))
        num_to_remove = min(num_to_remove, n)  # Ensure we don't remove more than we have
        num_to_keep = n - num_to_remove

        return sorted_data[:num_to_keep]

    def keep_top_1_percent(self, data):
        """
        Keeps the top 1% of highest values from an unsorted list.

        Parameters:
        data (array-like): Array of numerical values (unsorted).

        Returns:
        array-like: A new array with the top 1% highest values conserved.
            If the input array is empty, returns an empty array.
        """
        if len(data) == 0:
            return np.array([])

        sorted_data = np.sort(data)
        n = len(sorted_data)
        num_to_keep = int(round(0.01 * n))
        num_to_keep = max(num_to_keep, 1)  # Ensure we keep at least one element

        return sorted_data[-num_to_keep:]


    # Metadata Storage functions
    def update_refgroups_tracking(self, file_path):
        """
        Tracks unique REFGROUPs and associates each image name with its refgroup number.
        Saves both dictionaries as JSON files in ScanCrop/output.
        """
        # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        # Paths
        if root_dir:
            refgroup_path = os.path.join(root_dir, "json", "REFGROUP.json")
            output_dir = os.path.join(root_dir, "output")
        else:
            refgroup_path = os.path.join(script_dir, "REFGROUP.json")
            output_dir = os.path.join(script_dir, "output")
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

     # Load previously saved dictionaries if they exist
        refgroups_dict_path = os.path.join(output_dir, "refgroups_dict.json")
        image_to_refgroup_dict_path = os.path.join(output_dir, "image_to_refgroup_dict.json")

        if os.path.exists(refgroups_dict_path):
            try:
                with open(refgroups_dict_path, "r", encoding="utf-8") as f:
                    self.refgroups_dict = json.load(f)
            except Exception as e:
                print(f"Error loading refgroups_dict.json: {e}")
                self.refgroups_dict = {}
        else:
            self.refgroups_dict = {}

        if os.path.exists(image_to_refgroup_dict_path):
            try:
                with open(image_to_refgroup_dict_path, "r", encoding="utf-8") as f:
                    self.image_to_refgroup_dict = json.load(f)
            except Exception as e:
                print(f"Error loading image_to_refgroup_dict.json: {e}")
                self.image_to_refgroup_dict = {}
        else:
            self.image_to_refgroup_dict = {}

        # Load current REFGROUP
        if os.path.exists(refgroup_path):
            with open(refgroup_path, "r", encoding="utf-8") as f:
                current_refgroup = json.load(f)
        else:
            current_refgroup = {}

        # Check if current_refgroup already exists in refgroups_dict
        current_refgroup_str = json.dumps(current_refgroup, sort_keys=True)
        found_key = None
        for key, refgroup in self.refgroups_dict.items():
            if json.dumps(refgroup, sort_keys=True) == current_refgroup_str:
                found_key = key
                break

        image_name = os.path.basename(file_path)
        if found_key is None:
            # Add new refgroup
            new_key = f"refgroup_{len(self.refgroups_dict)+1}"
            self.refgroups_dict[new_key] = current_refgroup
            self.image_to_refgroup_dict[image_name] = new_key
        else:
            # Update or set image's refgroup
            self.image_to_refgroup_dict[image_name] = found_key

        # Save dictionaries to output folder
        with open(os.path.join(output_dir, "refgroups_dict.json"), "w", encoding="utf-8") as f:
            json.dump(self.refgroups_dict, f, ensure_ascii=False, indent=4)
        with open(os.path.join(output_dir, "image_to_refgroup_dict.json"), "w", encoding="utf-8") as f:
            json.dump(self.image_to_refgroup_dict, f, ensure_ascii=False, indent=4)

        print("Refgroups dict keys:", list(self.refgroups_dict.keys()))
        print("Image to refgroup dict:", self.image_to_refgroup_dict)

    def reload_refgroup_and_update_classes(self):
        """
        Reloads REFGROUP.json and updates self.classes_of_interest and self.classes_values_of_interest.
        """
        # Find ScanCrop root directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = None
        current_dir = script_dir
        while True:
            if os.path.basename(current_dir) == "ScanCrop":
                root_dir = current_dir
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:
                break
            current_dir = parent_dir

        if root_dir:
            refgroup_path = os.path.join(root_dir, "json", "REFGROUP.json")
        else:
            refgroup_path = os.path.join(script_dir, "REFGROUP.json")

        if os.path.exists(refgroup_path):
            try:
                with open(refgroup_path, 'r', encoding='utf-8') as f:
                    refgroup_data = json.load(f)
                if isinstance(refgroup_data, dict):
                    self.classes_of_interest = refgroup_data
                    self.classes_values_of_interest = []
                    for group_classes in self.classes_of_interest.values():
                        group_values = []
                        for key in group_classes:
                            for cat in self.parameters:
                                if key in self.parameters[cat]:
                                    group_values.append(int(self.parameters[cat][key]))
                                    break
                        self.classes_values_of_interest.append(group_values)
            except Exception as e:
                print(f"Error reloading REFGROUP.json: {e}")
        else:
            self.classes_of_interest = {}
            self.classes_values_of_interest = []


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1500x750+10+5")  # Set width x height in pixels (adjust as needed)
    app = ImageViewerApp(root)
    root.mainloop()
#function count: 66
# rgb_picture = [[(0, 0, 0) for _ in range(width)] for _ in range(height)]
# improvement : allow to retain top 10% or top 1% of the heights