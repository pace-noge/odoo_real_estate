{
    "name": "Real Estate",
    "version": "20.0.1.1.0",
    "depends": ["base", "mail"],
    "application": True,
    "data": [
        "security/estate_security.xml",
        "security/ir.access.csv",
        "data/mail_template_data.xml",
        "views/estate_menus.xml",
        "views/estate_property_views.xml",
        "views/estate_property_offer_views.xml",
        "views/estate_property_type_views.xml",
        "views/estate_property_tag_views.xml",
        "views/res_users_views.xml",
    ],
}
