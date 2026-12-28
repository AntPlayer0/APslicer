"""APslicer : écran de démarrage façon PrusaSlicer.
À gauche, sur fond sombre : le logo, « APslicer », la version, ce qui se charge (en orange) et quelques lignes
d'infos ; à droite, l'image d'APslicer (resources/images/apslicer_demarrage.jpg) ; en bas, la barre de progression."""
import re

FR = {
    "Free and open-source slicer for every FDM 3D printer: more than 2,500 printers and their filaments, ready to use.":
        "Slicer gratuit et libre pour toutes les imprimantes 3D FDM : plus de 2 500 imprimantes et leurs filaments, prêts à l'emploi.",
    "Based on %1%, itself based on Bambu Studio, PrusaSlicer and Slic3r by Alessandro Ranellucci and the RepRap community.":
        "Basé sur %1%, lui-même basé sur Bambu Studio, PrusaSlicer et Slic3r par Alessandro Ranellucci et la communauté RepRap.",
    "Made by AntPlayer. Licensed under the GNU AGPLv3.": "Créé par AntPlayer. Sous licence GNU AGPLv3.",
}

CLASSE = r'''class SplashScreen : public wxSplashScreen
{
    // APslicer : écran de démarrage (logo et infos à gauche, image à droite, barre de progression en bas)
public:
    // APslicer : taille de l écran de démarrage selon l écran où il s ouvre
    static wxSize aps_taille_demarrage(const wxPoint& pos)
    {
        int idx = pos == wxDefaultPosition ? wxNOT_FOUND : wxDisplay::GetFromPoint(pos);
        if (idx == wxNOT_FOUND) idx = 0;
        const wxRect zone = wxDisplay(unsigned(idx)).GetClientArea();
        int w = std::clamp(zone.GetWidth() / 3, std::min(FromDIP(560, nullptr), zone.GetWidth() * 45 / 100), 1400);
        int h = w * 9 / 16;
        if (h > zone.GetHeight() * 7 / 10) { h = zone.GetHeight() * 7 / 10; w = h * 16 / 9; }
        return wxSize(std::max(w, 320), std::max(h, 180));
    }

    SplashScreen(wxPoint pos = wxDefaultPosition)
        // No wxSPLASH_TIMEOUT: the splash is closed explicitly once MainFrame is shown.
        : wxSplashScreen(wxBitmap(aps_taille_demarrage(pos)), wxSPLASH_CENTRE_ON_SCREEN, 0, nullptr, wxID_ANY, wxDefaultPosition, wxDefaultSize,
#ifdef __APPLE__
            wxBORDER_NONE | wxFRAME_NO_TASKBAR | wxSTAY_ON_TOP
#else
            wxBORDER_NONE | wxFRAME_NO_TASKBAR
#endif // !__APPLE__
        )
    {
#if defined(__WXGTK__)
        Slic3r::GUI::remove_wayland_titlebar(this);
#endif
        this->SetPosition(pos);
        this->CenterOnScreen();

        scale_font(m_font_titre, 2.2f);
        scale_font(m_font_version, 1.15f);
        // APslicer : textes et logo à l échelle de l écran de démarrage
        m_echelle = std::clamp(double(m_window->GetClientSize().GetHeight()) / m_window->FromDIP(540), 0.45, 2.5);
        if (std::abs(m_echelle - 1.0) > 0.05)
            for (wxFont* f : {&m_font_titre, &m_font_version, &m_font_action, &m_font_infos})
                scale_font(*f, float(std::max(m_echelle, 0.85))); // jamais trop petit pour être lu

        const wxSize sz      = m_window->GetClientSize();
        const int    gauche  = int(sz.GetWidth() * 0.40);
        BitmapCache  bmp_cache;
        const int    logo    = int(m_window->FromDIP(96) * m_echelle); // APslicer : suit la taille
        if (wxBitmap* b = bmp_cache.load_svg("splash_logo", logo, logo)) m_logo_bmp = *b;

        // image de droite : remplit toute la zone (recadrée au centre), sans déformer
        wxImage photo;
        const wxString fichier = from_u8(Slic3r::resources_dir() + "/images/apslicer_demarrage.jpg");
        if (wxFileExists(fichier) && photo.LoadFile(fichier, wxBITMAP_TYPE_JPEG) && photo.IsOk()) {
            const int    w = sz.GetWidth() - gauche, h = sz.GetHeight();
            const double e = std::max(double(w) / photo.GetWidth(), double(h) / photo.GetHeight());
            photo.Rescale(std::max(1, int(photo.GetWidth() * e + 0.5)), std::max(1, int(photo.GetHeight() * e + 0.5)), wxIMAGE_QUALITY_HIGH);
            photo = photo.GetSubImage(wxRect((photo.GetWidth() - w) / 2, (photo.GetHeight() - h) / 2, w, h));
            m_photo_bmp = wxBitmap(photo);
        }

        m_window->Bind(wxEVT_PAINT, &SplashScreen::OnPaint, this);
        m_window->Refresh();
        m_window->Update();
    }

    // texte coupé en lignes qui tiennent dans « largeur »
    static wxArrayString couper(wxDC& dc, const wxString& texte, int largeur)
    {
        wxArrayString lignes;
        wxString      ligne;
        for (const wxString& mot : wxSplit(texte, ' ', 0)) {
            const wxString essai = ligne.empty() ? mot : ligne + " " + mot;
            if (!ligne.empty() && dc.GetTextExtent(essai).GetWidth() > largeur) { lignes.Add(ligne); ligne = mot; }
            else ligne = essai;
        }
        if (!ligne.empty()) lignes.Add(ligne);
        return lignes;
    }

    void OnPaint(wxPaintEvent& evt)
    {
        wxPaintDC    dc(m_window);
        const wxSize c_sz   = m_window->GetClientSize();
        const int    gauche = int(c_sz.GetWidth() * 0.40);
        auto E = [this](int v) { return int(m_window->FromDIP(v) * m_echelle + 0.5); }; // APslicer : à l échelle
        const int    marge  = E(28);

        dc.SetBackground(wxBrush(wxColour("#2B2D31")));
        dc.Clear();
        if (m_photo_bmp.IsOk())
            dc.DrawBitmap(m_photo_bmp, gauche, 0, false);
        else {
            dc.SetPen(*wxTRANSPARENT_PEN);
            dc.SetBrush(wxBrush(wxColour("#1E2024")));
            dc.DrawRectangle(gauche, 0, c_sz.GetWidth() - gauche, c_sz.GetHeight());
        }

        // APslicer : bloc de gauche centré dans sa colonne
        auto centre = [gauche](int largeur_elt) { return std::max(0, (gauche - largeur_elt) / 2); };
        int y = marge;
        if (m_logo_bmp.IsOk()) {
            dc.DrawBitmap(m_logo_bmp, centre(m_logo_bmp.GetWidth()), y, true);
            y += m_logo_bmp.GetHeight() + E(18);
        }
        dc.SetTextForeground(wxColour("#F2F2F2"));
        dc.SetFont(m_font_titre);
        dc.DrawText("APslicer", centre(dc.GetTextExtent("APslicer").GetWidth()), y);
        y += dc.GetTextExtent("APslicer").GetHeight() + E(2);

        dc.SetFont(m_font_version);
        dc.DrawText(m_text_version, centre(dc.GetTextExtent(m_text_version).GetWidth()), y);
        y += dc.GetTextExtent(m_text_version).GetHeight() + E(14);

        dc.SetTextForeground(::aptheme::accent_texte(true)); // éclaircie s'il le faut : le fond est toujours sombre
        dc.SetFont(m_font_action);
        const int y_action = y;
        for (const wxString& l : couper(dc, m_text_action, gauche - 2 * marge)) {
            dc.DrawText(l, centre(dc.GetTextExtent(l).GetWidth()), y);
            y += dc.GetTextExtent("Ag").GetHeight();
        }
        // place de deux lignes toujours gardée : le bas ne saute pas quand l étape affichée change
        if (y - y_action < 2 * dc.GetTextExtent("Ag").GetHeight()) y = y_action + 2 * dc.GetTextExtent("Ag").GetHeight();
        y += E(14);

        dc.SetTextForeground(wxColour("#C9CBD0"));
        dc.SetFont(m_font_infos);
        const int largeur = gauche - 2 * marge;
        const int ligne_h = dc.GetTextExtent("Ag").GetHeight();
        // APslicer : sur un petit écran de démarrage, on garde les dernières phrases (tout est aussi dans « À propos »)
        std::vector<wxArrayString> paras;
        for (const wxString& para : { _L("Free and open-source slicer for every FDM 3D printer: more than 2,500 printers and their filaments, ready to use."),
                                      format_wxstr(_L("Based on %1%, itself based on Bambu Studio, PrusaSlicer and Slic3r by Alessandro Ranellucci and the RepRap community."), "OrcaSlicer"),
                                      _L("Made by AntPlayer. Licensed under the GNU AGPLv3.") })
            paras.push_back(couper(dc, para, largeur));
        auto hauteur = [&]() {
            int h = 0;
            for (const wxArrayString& p : paras) h += int(p.size()) * ligne_h + E(10);
            return h;
        };
        while (paras.size() > 1 && y + hauteur() > c_sz.GetHeight() - E(12)) paras.erase(paras.begin());
        for (const wxArrayString& p : paras) {
            for (const wxString& l : p) { dc.DrawText(l, centre(dc.GetTextExtent(l).GetWidth()), y); y += ligne_h; }
            y += E(10);
        }

        const int    progress_h = E(4);
        const wxRect progress_rc(0, c_sz.GetHeight() - progress_h, c_sz.GetWidth(), progress_h);
        dc.SetPen(*wxTRANSPARENT_PEN);
        dc.SetBrush(wxBrush(wxColour("#3A3D44")));
        dc.DrawRectangle(progress_rc);
        const int fill_width = progress_rc.GetWidth() * m_progress / 100;
        if (fill_width > 0) {
            dc.SetBrush(wxBrush(::aptheme::accent()));
            dc.DrawRectangle(0, progress_rc.GetTop(), fill_width, progress_h);
        }
    }

    void SetText(const wxString& text, int progress)
    {
        int calc_progress = std::max(m_progress, std::clamp(progress, 0, 100));
        if (m_text_action != text || m_progress != calc_progress){
            m_text_action = text;
            m_progress = calc_progress;
            m_window->Refresh();
            m_window->Update();
#ifdef __WXOSX__
        // without this code splash screen wouldn't be updated under OSX
        wxYield();
#endif
        }
    }

    // Keep the splash alive until it is explicitly destroyed (see the Orca note: a stray click or key press
    // must not destroy it while on_init_inner() still holds the pointer).
    int FilterEvent(wxEvent& /*event*/) override { return wxEventFilter::Event_Skip; }

    void scale_font(wxFont& font, float scale)
    {
#ifdef __WXMSW__
        wxNativeFontInfo nfi= *font.GetNativeFontInfo();
        float pointSizeNew  = scale * font.GetPointSize();
        nfi.lf.lfHeight     = nfi.GetLogFontHeightAtPPI(pointSizeNew, get_dpi_for_window(this));
        nfi.pointSize       = pointSizeNew;
        font = wxFont(nfi);
#else
        font.Scale(scale);
#endif //__WXMSW__
    }

private:
    wxBitmap m_logo_bmp;
    wxBitmap m_photo_bmp;

    wxString m_text_version = GUI_App::format_display_version();
    wxString m_text_action  = _L("Loading configuration") + dots;
    int      m_progress     = 0;

    wxFont m_font_titre   = Label::Head_16;
    wxFont m_font_version = Label::Body_14;
    wxFont m_font_action  = Label::Head_14;
    wxFont m_font_infos   = Label::Body_13;
    double m_echelle      = 1.0; // APslicer : taille de l écran de démarrage / taille de base
};
'''


def appliquer(patch):
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'class SplashScreen : public wxSplashScreen\n\{\n(?!    // APslicer : écran de démarrage)[\s\S]*?\n    wxFont m_font_action  = Label::Body_16;\n\};\n'),
         lambda m: CLASSE),
    ])
