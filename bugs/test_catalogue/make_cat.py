from dispersion import Reader, get_config, Catalogue
config = get_config()
config['Modules']['RefractiveIndexInfo'] = False
config['Interactive'] = False
config['Path'] = "/home/numerik/bzfmanle/Scripts/Python/dispersion/bugs/test_catalogue"
cat = Catalogue(config=config, rebuild='All')
cat.save_to_file()
