# Instructions de Construction du Fichier MSI

## Configuration Requise

### 1. Installer WiX Toolset

Le WiX Toolset est nécessaire pour créer des fichiers MSI sur Windows.

**Téléchargement :**
- Site officiel : [https://wixtoolset.org/releases/](https://wixtoolset.org/releases/)
- Version recommandée : WiX Toolset v3.11 ou supérieur

**Installation :**
1. Téléchargez le fichier `.exe` d'installation
2. Exécutez l'installateur
3. Ajoutez le répertoire `bin` de WiX à votre PATH système :
   - Chemin typique : `C:\Program Files (x86)\WiX Toolset v3.11\bin`

**Vérification de l'installation :**
```cmd
candle.exe -?
light.exe -?
```

### 2. Installer PyInstaller

PyInstaller est utilisé pour compiler l'application Python en exécutable.

```cmd
pip install pyinstaller
```

### 3. Préparer l'Icône

Assurez-vous d'avoir un fichier `icon.ico` dans le répertoire racine du projet.

---

## Construction du MSI

### Méthode Automatique (Recommandée)

Exécutez simplement le script batch :

```cmd
build_msi.bat
```

Le script effectuera automatiquement :
1. Vérification de l'installation de WiX
2. Compilation de l'application avec PyInstaller
3. Création du fichier de licence
4. Compilation du fichier WiX
5. Création du fichier MSI final

### Méthode Manuelle

Si vous préférez construire manuellement :

#### Étape 1 : Compiler l'application
```cmd
pyinstaller --name "ETUSAT_APPROVISIONNEMENT" ^
            --onedir ^
            --windowed ^
            --icon=icon.ico ^
            --add-data "src;src" ^
            --add-data "app.db;." ^
            main.py
```

#### Étape 2 : Compiler le fichier WiX
```cmd
candle.exe installer.wxs -out installer.wixobj
```

#### Étape 3 : Créer le MSI
```cmd
light.exe installer.wixobj -out "ETUSAT_APPROVISIONNEMENT_Setup.msi" -ext WixUIExtension
```

---

## Fichier MSI Généré

Le fichier MSI sera créé dans le répertoire racine :
- **Nom :** `ETUSAT_APPROVISIONNEMENT_Setup.msi`
- **Taille :** Variable (selon les dépendances)

---

## Installation sur les Machines Cibles

### Installation Simple
Double-cliquez sur le fichier `.msi` et suivez l'assistant d'installation.

### Installation Silencieuse (sans interface)
```cmd
msiexec /i ETUSAT_APPROVISIONNEMENT_Setup.msi /qn
```

### Installation avec Log
```cmd
msiexec /i ETUSAT_APPROVISIONNEMENT_Setup.msi /l*v install.log
```

### Désinstallation
```cmd
msiexec /x ETUSAT_APPROVISIONNEMENT_Setup.msi /qn
```

---

## Compatibilité Windows

Le fichier MSI est compatible avec :
- ✅ Windows 7 (SP1 ou supérieur)
- ✅ Windows 8 / 8.1
- ✅ Windows 10
- ✅ Windows 11

**Note :** Pour Windows 7, assurez-vous que les mises à jour suivantes sont installées :
- .NET Framework 4.5 ou supérieur
- Windows Installer 4.5 ou supérieur

---

## Dépannage

### Erreur : "candle.exe not found"
**Solution :** Ajoutez le répertoire bin de WiX à votre PATH système.

### Erreur : "PyInstaller failed"
**Solution :** Vérifiez que toutes les dépendances Python sont installées :
```cmd
pip install -r requirements.txt
```

### Le MSI ne s'installe pas
**Solution :** 
1. Vérifiez les logs d'installation
2. Exécutez en tant qu'administrateur
3. Désinstallez les versions précédentes

### Fichiers manquants après installation
**Solution :** Modifiez `installer.wxs` pour inclure tous les fichiers nécessaires dans le dossier `dist/`.

---

## Personnalisation

### Changer le GUID du produit
Dans `installer.wxs`, modifiez la ligne :
```xml
UpgradeCode="12345678-1234-1234-1234-123456789012"
```

**Important :** Utilisez un GUID unique généré avec :
```cmd
powershell -Command "[guid]::NewGuid()"
```

### Modifier l'icône
Remplacez `icon.ico` par votre propre icône.

### Ajouter des fichiers supplémentaires
Dans `installer.wxs`, ajoutez des composants dans la section `ComponentGroup`.

---

## Distribution

Une fois le fichier MSI créé, vous pouvez :
1. Le distribuer par email
2. Le placer sur un partage réseau
3. L'intégrer dans un système de déploiement (SCCM, GPO, etc.)
4. Le télécharger sur un serveur web

---

## Notes Importantes

- Le fichier MSI contient tous les fichiers nécessaires (application, DLLs, base de données)
- L'installation créera des raccourcis sur le Bureau et dans le Menu Démarrer
- L'application sera installée dans `C:\Program Files\ETUSAT APPROVISIONNEMENT\`
- La désinstallation peut être effectuée via le Panneau de configuration

---

## Support

Pour toute question ou problème, contactez l'équipe de support ETUSAT.
