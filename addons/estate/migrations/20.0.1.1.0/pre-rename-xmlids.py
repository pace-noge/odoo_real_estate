def migrate(cr, version):
    renamed = {
        "estate_property_view_tree": "estate_property_view_list",
        "estate_property_offer_view_tree": "estate_property_offer_view_list",
        "estate_property_tag_view_tree": "estate_property_tag_view_list",
        "estate_property_type_view_tree": "estate_property_type_view_list",
        "res_users_view_form": "view_users_form",
        "estate_property_root": "estate_property_menu_root",
        "estate_property_first_level_menu": "estate_property_menu_advertisements",
        "estate_property_type_first_level_menu": "estate_property_menu_settings",
    }
    for old_name, new_name in renamed.items():
        cr.execute(
            "UPDATE ir_model_data SET name = %s WHERE module = 'estate' AND name = %s",
            (new_name, old_name),
        )

    # The old tag and type search views shared an XML ID. Its target depends on load order.
    cr.execute(
        """
        UPDATE ir_model_data AS data
           SET name = 'estate_property_tag_view_search'
          FROM ir_ui_view AS view
         WHERE data.module = 'estate'
           AND data.name = 'estate_property_type_view_search'
           AND data.model = 'ir.ui.view'
           AND data.res_id = view.id
           AND view.model = 'estate.property.tag'
        """
    )
