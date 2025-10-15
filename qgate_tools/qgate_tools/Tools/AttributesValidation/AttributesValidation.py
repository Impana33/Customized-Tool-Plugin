import os
import csv
from qgis.core import QgsVectorLayer, Qgis

def compare_layers(iface,input_layer, reference_layer, id_column, column_list):
    try:
        # Check if layers are valid
        if not input_layer.isValid():
            iface.messageBar().pushMessage("Error", "Input layer is not valid.", level=Qgis.Critical)
            return

        if not reference_layer.isValid():
            iface.messageBar().pushMessage("Error", "Reference layer is not valid.", level=Qgis.Critical)
            return
        # Convert column list string to a list
        columns = [col.strip() for col in column_list.split(',')]

        # Create a dictionary from reference layer features for quick lookup
        reference_features = {feature[id_column]: feature for feature in reference_layer.getFeatures()}

        # Prepare the output CSV file path
        csv_file_path = os.path.join(os.path.dirname(input_layer.dataProvider().dataSourceUri()), "comparison_report.csv")

        #csv_file_path = os.path.splitext(os.path.dirname(input_layer.dataProvider().dataSourceUri()))[0] + '_comparison_report.csv'

        # Open the CSV file for writing
        with open(csv_file_path, mode='w', newline='') as csv_file:
            csv_writer = csv.writer(csv_file)
            # Write the header
            header = ['ID']
            for column in columns:
                header.extend([f"{column} (In)", f"{column} (Ref)"])
            csv_writer.writerow(header)

            # Loop through input layer features
            for input_feature in input_layer.getFeatures():
                input_id = input_feature[id_column]

                if input_id in reference_features:
                    reference_feature = reference_features[input_id]
                    row = [input_id]
                    has_difference = False

                    # Compare the specified columns
                    for column in columns:
                        input_value = input_feature[column]
                        reference_value = reference_feature[column]

                        if input_value != reference_value:
                            row.extend([input_value, reference_value])
                            has_difference = True
                        else:
                            row.extend(['', ''])

                    if has_difference:
                        csv_writer.writerow(row)

        iface.messageBar().pushMessage("Success", f"Comparison report saved to {csv_file_path}", level=0)

    except Exception as e:
        iface.messageBar().pushMessage("Error", str(e), level=3)
