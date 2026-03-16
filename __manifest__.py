{
    'name': 'Real Estate',
    'version': '1.0',
    'category': 'Real Estate',
    'summary': 'Real Estate Advertisement Module',
    'depends': ['base','sale'],
    'application': True,
    'installable': True,
    'sequence':-1,

'data': [
    'security/ir.model.access.csv',
    'views/estate_property_views.xml',
    'views/estate_property_type_views.xml',
    'views/res_users_views.xml',
    'views/estate_menus.xml',

],
}

