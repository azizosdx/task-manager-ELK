import pandas as pd
import json

def validate_file(file, extension):

    try:
        if extension == "csv":
            df = pd.read_csv(file, nrows=10)
            return True, df.head(10).to_dict()

        elif extension == "json":
            file.seek(0)
            data = json.load(file)
            preview = data[:10] if isinstance(data, list) else data
            return True, preview

        elif extension == "txt":
            file.seek(0)
            lines = file.readlines()[:10]
            return True, [l.decode("utf-8") for l in lines]

        else:
            return False, "Format non supporté"

    except Exception as e:
        return False, f"Erreur validation: {str(e)}"
