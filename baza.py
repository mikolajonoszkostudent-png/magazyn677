import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

# --- KONFIGURACJA BAZY DANYCH ---
# Podmień poniższy URL na swoje dane (np. z Supabase lub lokalny SQLite)
# Format: postgresql://user:password@host:port/dbname
DB_URL = "sqlite:///moją_baza.db" 

engine = create_engine(DB_URL)
Session = sessionmaker(bind=engine)
Base = declarative_base()

# --- MODELE ---
class Kategoria(Base):
    __tablename__ = 'kategorie'
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    nazwa = Column(String, nullable=False)
    opis = Column(String, nullable=True)
    produkty = relationship("Produkt", back_populates="kategoria", cascade="all, delete-orphan")

class Produkt(Base):
    __tablename__ = 'produkty'
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    nazwa = Column(String, nullable=False)
    cena = Column(Integer)
    kategoria_id = Column(BigInteger, ForeignKey('kategorie.id'))
    kategoria = relationship("Kategoria", back_populates="produkty")

# Utworzenie tabel w bazie (jeśli nie istnieją)
Base.metadata.create_all(engine)

# --- UI STREAMLIT ---
st.title("Zarządzanie Kategoriami i Produktami")

tabs = st.tabs(["Kategorie", "Produkty"])

# --- TAB: KATEGORIE ---
with tabs[0]:
    st.header("Zarządzaj Kategoriami")
    
    # Formularz dodawania
    with st.form("add_category"):
        nazwa_kat = st.text_input("Nazwa kategorii")
        opis_kat = st.text_area("Opis (opcjonalnie)")
        submit_kat = st.form_submit_button("Dodaj kategorię")
        
        if submit_kat and nazwa_kat:
            session = Session()
            nowa_kat = Kategoria(nazwa=nazwa_kat, opis=opis_kat)
            session.add(nowa_kat)
            session.commit()
            session.close()
            st.success(f"Dodano kategorię: {nazwa_kat}")

    # Lista i usuwanie
    session = Session()
    kategorie = session.query(Kategoria).all()
    if kategorie:
        df_kat = pd.DataFrame([(k.id, k.nazwa, k.opis) for k in kategorie], columns=['ID', 'Nazwa', 'Opis'])
        st.table(df_kat)
        
        kat_do_usuniecia = st.selectbox("Wybierz kategorię do usunięcia", options=[k.id for k in kategorie], format_func=lambda x: next(k.nazwa for k in kategorie if k.id == x))
        if st.button("Usuń kategorię"):
            kat_obj = session.query(Kategoria).filter(Kategoria.id == kat_do_usuniecia).first()
            session.delete(kat_obj)
            session.commit()
            st.rerun()
    session.close()

# --- TAB: PRODUKTY ---
with tabs[1]:
    st.header("Zarządzaj Produktami")
    
    session = Session()
    kategorie = session.query(Kategoria).all()
    
    if not kategorie:
        st.warning("Najpierw dodaj kategorię!")
    else:
        with st.form("add_product"):
            nazwa_prod = st.text_input("Nazwa produktu")
            kat_id = st.selectbox("Kategoria", options=[k.id for k in kategorie], format_func=lambda x: next(k.nazwa for k in kategorie if k.id == x))
            submit_prod = st.form_submit_button("Dodaj produkt")
            
            if submit_prod and nazwa_prod:
                nowy_prod = Produkt(nazwa=nazwa_prod, kategoria_id=kat_id)
                session.add(nowy_prod)
                session.commit()
                st.success(f"Dodano produkt: {nazwa_prod}")

        # Lista produktów
        produkty = session.query(Produkt).all()
        if produkty:
            df_prod = pd.DataFrame([(p.id, p.nazwa, p.kategoria.nazwa) for p in produkty], columns=['ID', 'Nazwa', 'Kategoria'])
            st.table(df_prod)
            
            prod_do_usuniecia = st.selectbox("Wybierz produkt do usunięcia", options=[p.id for p in produkty], format_func=lambda x: next(p.nazwa for p in produkty if p.id == x))
            if st.button("Usuń produkt"):
                prod_obj = session.query(Produkt).filter(Produkt.id == prod_do_usuniecia).first()
                session.delete(prod_obj)
                session.commit()
                st.rerun()
    session.close()
