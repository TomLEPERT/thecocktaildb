import streamlit as st
import requests
import pandas as pd

BASE = "https://www.thecocktaildb.com/api/json/v1/1"

# --- Fonction de recherche / extraction cocktail ---
def search_cocktail(name: str):
    url = f"{BASE}/search.php"
    resp = requests.get(url, params={"s": name})
    resp.raise_for_status()
    data = resp.json()
    drinks = data.get("drinks")
    if not drinks:
        return None
    drink = drinks[0]
    result = {
        "name": drink.get("strDrink"),
        "image": drink.get("strDrinkThumb"),
    }
    # ingrédients + mesures
    ingredients = []
    for i in range(1, 16):
        ing = drink.get(f"strIngredient{i}")
        meas = drink.get(f"strMeasure{i}")
        if ing and ing.strip():
            ingredients.append({
                "ingredient": ing.strip(),
                "measure": meas.strip() if meas else None
            })
    result["ingredients"] = ingredients
    # instructions multilingues
    instructions = {}
    for k, v in drink.items():
        if k.startswith("strInstructions") and v and v.strip():
            lang = k[len("strInstructions"):]  # ""=EN, "FR", "DE", ...
            code = lang.lower() if lang else "en"
            instructions[code] = v.strip()
    result["instructions"] = instructions
    return result

# --- Fonction cocktail aléatoire ---
def random_cocktail():
    url = f"{BASE}/random.php"
    resp = requests.get(url)
    resp.raise_for_status()
    data = resp.json()
    drinks = data.get("drinks")
    if not drinks:
        return None
    drink = drinks[0]
    # on réutilise la même logique
    return search_cocktail(drink.get("strDrink"))

# --- Streamlit app ---
st.title("🍹 Cocktail Explorer")

# Champ texte pour recherche
cocktail_name = st.text_input("Recherche de cocktail :")

# Sélecteur de langue pour instructions
lang = st.selectbox("Langue des instructions :", ["EN", "FR", "ES", "DE", "IT"]).lower()

col1, col2 = st.columns(2)

with col1:
    search_button = st.button("Chercher")
with col2:
    random_button = st.button("Cocktail aléatoire")

cocktail_data = None

# --- Gestion des boutons ---
if search_button and cocktail_name.strip():
    cocktail_data = search_cocktail(cocktail_name.strip())
elif random_button:
    cocktail_data = random_cocktail()

# --- Affichage ---
if cocktail_data:
    st.subheader(cocktail_data["name"])
    st.image(cocktail_data["image"], width=True)

    st.markdown("**Ingrédients :**")
    df_ing = pd.DataFrame(cocktail_data["ingredients"])
    st.table(df_ing)

    st.markdown("**Instructions :**")
    instr = cocktail_data["instructions"].get(lang)
    if instr:
        st.write(instr)
    else:
        st.write(f"Instructions non disponibles en {lang.upper()}")
elif (search_button or random_button):
    st.error("Cocktail non trouvé 😢")
