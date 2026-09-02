from django.apps import AppConfig


class DauthConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dauth'

    def ready(self):
        import dauth.signals




#pego no site ia
#from django.apps import AppConfig

#class AccountsConfig(AppConfig):
#    default_auto_field = 'django.db.models.BigAutoField'
#    name = 'accounts'

#    def ready(self):
#        import accounts.signals # Importe o seu arquivo signals.py