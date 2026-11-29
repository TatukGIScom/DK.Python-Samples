# =============================================================================
# This source code is a part of TatukGIS Developer Kernel.
# =============================================================================
#
# PrintPreview Sample - Python (PDK / PvlForm)
#
# Demonstrates how to preview and print a map page with a custom layout.
#
# Key concepts shown:
#   - TGIS_PvlControlPrintPreview - print preview embedded in the form.
#   - TGIS_PvlControlPrintPreviewSimple - preview window that can also print
#     the page on a printer.
#   - TGIS_PrintManagerUniversal - title, subtitle, footer and their fonts.
#   - PrintPageEvent - custom page layout with the map, legend, page number,
#     title and subtitle. "Standard print" switches to the default layout.
#   - Editing the title and subtitle fonts in a font dialog; its Apply button
#     refreshes the preview.
#
# Layout:
#   Top:    preview buttons
#   Middle: legend, map viewer, title and subtitle settings
#   Bottom: embedded print preview
# =============================================================================

import tatukgis_pdk as pdk


class PrintPreviewForm(pdk.TGIS_PvlForm):
    """
    Main application window for the PrintPreview sample.

    Inherits from TGIS_PvlForm which provides the cross-platform windowing
    surface used by the TatukGIS Python PDK. The window has a fixed size
    (see main()).
    """

    def __init__(self, _owner, _style=None, _icons=None):
        """
        Creates the form controls, opens the sample project and shows the
        first page in the embedded preview.
        """
        self.create_controls()
        self.form_create(self)

    # =========================================================================
    # Sample code
    # =========================================================================

    def Button1_click(self, _sender):
        """
        Shows page 1 in the embedded print preview.

        The second argument of Preview() is the printer; None uses the system
        printer.
        """
        self.GIS_ControlPrintPreview1.Preview(1, None, self.printManager)

    def Button2_click(self, _sender):
        """
        Opens the print preview window, from which the page can be printed.
        """
        self.GIS_ControlPrintPreviewSimple1.Preview(self.printManager)

    def form_create(self, _sender):
        """
        Opens the Poland sample project and sets up the print manager:
        title, subtitle, footer, their fonts and the PrintPageEvent.
        """
        self.GIS.Open(
            pdk.TGIS_Utils.GisSamplesDataDirDownload() +
            "/World/Countries/Poland/DCW/poland.ttkproject"
        )

        self.printManager = pdk.TGIS_PrintManagerUniversal()
        self.printManager.Title = self.edPrintTitle.Text
        self.printManager.Subtitle = self.edPrintSubTitle.Text
        self.printManager.Footer = "Footer"

        self.printManager.TitleFont.Name = "Arial"
        self.printManager.TitleFont.Size = 36
        self.printManager.TitleFont.Style = [pdk.TGIS_FontStyle().Bold]
        self.printManager.TitleFont.Color = pdk.TGIS_Color.Black

        self.printManager.SubtitleFont.Name = "Arial"
        self.printManager.SubtitleFont.Size = 14
        self.printManager.SubtitleFont.Style = [pdk.TGIS_FontStyle().Italic]
        self.printManager.SubtitleFont.Color = pdk.TGIS_Color.Black

        self.printManager.FooterFont.Name = "Arial"
        self.printManager.FooterFont.Size = 8
        self.printManager.FooterFont.Style = []
        self.printManager.FooterFont.Color = pdk.TGIS_Color.Black

        self.printManager.PrintPageEvent = self.GISPrintPage
        self.GIS_ControlPrintPreview1.Preview(1, None, self.printManager)

    def GISPrintPage(self, _sender, _printManager, _lastpage):
        """
        PrintPageEvent handler that draws the whole page.

        Draws the map on the left, the legend on the right, and the page
        number, title and subtitle using the texts and fonts of the print
        manager. _lastpage is a VarParameter - set its Value to True to end
        the print job after the current page.
        """
        pm = _printManager
        pr = pm.Printer

        rnd = pr.Renderer

        def inch(_value):
            return round(_value * rnd.PPI)

        # left panel
        r = pdk.TRect()
        r.Left = inch(0.2)
        r.Top = inch(0.5)
        r.Right = pr.PageWidth
        r.Bottom = pr.PageHeight

        # left panel: gray rectangle
        r.Right = r.Right - pr.TwipsToX(2 * 1440) - inch(0.2)
        rnd.CanvasBrush.Color = pdk.TGIS_Color.Gray
        rnd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid
        rnd.CanvasPen.Style = pdk.TGIS_PenStyle().Clear
        rnd.CanvasDrawRectangle(r)

        # left panel: white rectangle
        r.Left = r.Left - inch(0.1)
        r.Top = r.Top - inch(0.1)
        r.Right = r.Right - inch(0.1)
        r.Bottom = r.Bottom - inch(0.1)
        rnd.CanvasBrush.Color = pdk.TGIS_Color.White
        rnd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid
        rnd.CanvasPen.Style = pdk.TGIS_PenStyle().Clear
        rnd.CanvasDrawRectangle(r)
        # a copy - plain assignment would share the TRect
        fr = pdk.TRect(r.Left, r.Top, r.Right, r.Bottom)

        # left panel: map
        r.Left = r.Left + inch(0.1)
        r.Top = r.Top + inch(0.1)
        r.Right = r.Right - inch(0.1)
        r.Bottom = r.Bottom - inch(0.1)
        scale = pdk.VarParameter()
        scale.Value = 0.0
        # 'scale' returned by the function is the real map scale used during
        # printing. It should be passed to the following DrawControl methods.
        # If legend or scale controls have to be printed before map (for some
        # reason) use the following frame:
        #    scale.Value = 0.0
        #    pm.GetDrawingParams(self.GIS, self.GIS.Extent, r, scale) ...
        #    pm.DrawControl(self.GIS_ControlLegend1, r1, scale.Value) ...
        #    pm.DrawMap(self.GIS, self.GIS.Extent, r, scale)
        pm.DrawMap(self.GIS, self.GIS.Extent, r, scale)
        mr = pdk.TRect(r.Left, r.Top, r.Right, r.Bottom)

        # left panel: black frame
        rnd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Clear
        rnd.CanvasPen.Color = pdk.TGIS_Color.Black
        rnd.CanvasPen.Style = pdk.TGIS_PenStyle().Solid
        rnd.CanvasDrawRectangle(fr)

        # right panel
        r.Left = 0
        r.Top = inch(0.5)
        r.Right = pr.PageWidth
        r.Bottom = pr.PageHeight

        # right panel: gray rectangle
        r.Left = r.Right - pr.TwipsToX(2 * 1440)
        rnd.CanvasBrush.Color = pdk.TGIS_Color.Gray
        rnd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid
        rnd.CanvasPen.Style = pdk.TGIS_PenStyle().Clear
        rnd.CanvasDrawRectangle(r)

        # right panel: white rectangle
        r.Left = r.Left - inch(0.1)
        r.Top = r.Top - inch(0.1)
        r.Right = r.Right - inch(0.1)
        r.Bottom = r.Bottom - inch(0.1)
        rnd.CanvasBrush.Color = pdk.TGIS_Color.White
        rnd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid
        rnd.CanvasPen.Style = pdk.TGIS_PenStyle().Clear
        rnd.CanvasDrawRectangle(r)
        fr = pdk.TRect(r.Left, r.Top, r.Right, r.Bottom)

        # right panel: legend
        r.Left = r.Left + inch(0.1)
        r.Top = r.Top + inch(0.1)
        r.Right = r.Right - inch(0.1)
        r.Bottom = r.Bottom - inch(0.1)
        pm.DrawControl(self.GIS_ControlLegend1, r, scale.Value)

        # right panel: black frame
        rnd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Clear
        rnd.CanvasPen.Color = pdk.TGIS_Color.Black
        rnd.CanvasPen.Style = pdk.TGIS_PenStyle().Solid
        rnd.CanvasDrawRectangle(fr)

        r = mr
        # page number
        rnd.CanvasBrush.Color = pdk.TGIS_Color.White
        rnd.CanvasFont.Name = "Arial"
        rnd.CanvasFont.Size = 12
        rnd.CanvasFont.Color = pdk.TGIS_Color.Black
        txt = "Page %d" % pr.PageNumber
        h = rnd.CanvasTextExtent(txt).Y
        w = rnd.CanvasTextExtent(txt).X
        x = r.Left
        rnd.CanvasDrawText(pdk.TRect(x, r.Bottom - h,
                                     x + w, r.Bottom),
                           "Page %d" % pr.PageNumber)

        # title
        rnd.CanvasFont.Name = pm.TitleFont.Name
        rnd.CanvasFont.Size = pm.TitleFont.Size
        rnd.CanvasFont.Style = pm.TitleFont.Style
        rnd.CanvasFont.Color = pm.TitleFont.Color
        h = rnd.CanvasTextExtent(pm.Title).Y
        w = rnd.CanvasTextExtent(pm.Title).X
        x = (r.Left + r.Right - w) // 2
        rnd.CanvasDrawText(pdk.TRect(x, pr.TwipsToY(720),
                                     x + w, pr.TwipsToY(720) + h),
                           pm.Title)
        h_margin = h

        # subtitle
        rnd.CanvasFont.Name = pm.SubtitleFont.Name
        rnd.CanvasFont.Size = pm.SubtitleFont.Size
        rnd.CanvasFont.Style = pm.SubtitleFont.Style
        rnd.CanvasFont.Color = pm.SubtitleFont.Color
        h = rnd.CanvasTextExtent(pm.Subtitle).Y
        w = rnd.CanvasTextExtent(pm.Subtitle).X
        x = (r.Left + r.Right - w) // 2
        rnd.CanvasDrawText(pdk.TRect(x, pr.TwipsToY(720) + h_margin,
                                     x + w, pr.TwipsToY(720) + h_margin + h),
                           pm.Subtitle)

        _lastpage.Value = True

    def btTitleFont_click(self, _sender):
        """
        Opens the font dialog for the print title and stores the selected
        font in the print manager.
        """
        self.dlgFontT.Font.Name = self.printManager.TitleFont.Name
        self.dlgFontT.Font.Size = self.printManager.TitleFont.Size
        self.dlgFontT.Font.Style = self.printManager.TitleFont.Style
        self.dlgFontT.Font.Color = self.printManager.TitleFont.Color
        if not self.dlgFontT.Execute():
            return
        self.printManager.TitleFont.Name = self.dlgFontT.Font.Name
        self.printManager.TitleFont.Size = self.dlgFontT.Font.Size
        self.printManager.TitleFont.Style = self.dlgFontT.Font.Style
        self.printManager.TitleFont.Color = self.dlgFontT.Font.Color

    def btSubTitleFont_click(self, _sender):
        """
        Opens the font dialog for the print subtitle and stores the selected
        font in the print manager.
        """
        self.dlgFontST.Font.Name = self.printManager.SubtitleFont.Name
        self.dlgFontST.Font.Size = self.printManager.SubtitleFont.Size
        self.dlgFontST.Font.Style = self.printManager.SubtitleFont.Style
        self.dlgFontST.Font.Color = self.printManager.SubtitleFont.Color
        if not self.dlgFontST.Execute():
            return
        self.printManager.SubtitleFont.Name = self.dlgFontST.Font.Name
        self.printManager.SubtitleFont.Size = self.dlgFontST.Font.Size
        self.printManager.SubtitleFont.Style = self.dlgFontST.Font.Style
        self.printManager.SubtitleFont.Color = self.dlgFontST.Font.Color

    def dlgFontT_apply(self, _sender):
        """
        Apply button of the title font dialog - uses the font at once and
        refreshes the preview.
        """
        self.printManager.TitleFont.Name = self.dlgFontT.Font.Name
        self.printManager.TitleFont.Size = self.dlgFontT.Font.Size
        self.printManager.TitleFont.Style = self.dlgFontT.Font.Style
        self.printManager.TitleFont.Color = self.dlgFontT.Font.Color
        self.GIS_ControlPrintPreview1.Preview(1, None, self.printManager)

    def dlgFontST_apply(self, _sender):
        """
        Apply button of the subtitle font dialog - uses the font at once and
        refreshes the preview.
        """
        self.printManager.SubtitleFont.Name = self.dlgFontST.Font.Name
        self.printManager.SubtitleFont.Size = self.dlgFontST.Font.Size
        self.printManager.SubtitleFont.Style = self.dlgFontST.Font.Style
        self.printManager.SubtitleFont.Color = self.dlgFontST.Font.Color
        self.GIS_ControlPrintPreview1.Preview(1, None, self.printManager)

    def edPrintTitle_change(self, _sender):
        """
        Copies the edited title to the print manager.
        """
        self.printManager.Title = self.edPrintTitle.Text

    def edPrintSubTitle_change(self, _sender):
        """
        Copies the edited subtitle to the print manager.
        """
        self.printManager.Subtitle = self.edPrintSubTitle.Text

    def chkStandardPrint_change(self, _sender):
        """
        Switches between the custom layout (PrintPageEvent) and the standard
        print layout, then refreshes the preview.
        """
        if self.chkStandardPrint.Checked:
            self.printManager.PrintPageEvent = None
        else:
            self.printManager.PrintPageEvent = self.GISPrintPage

        self.GIS_ControlPrintPreview1.Preview(1, None, self.printManager)

    # =========================================================================
    # Platform specific (Python / PVL)
    # =========================================================================

    def create_controls(self):
        """
        Creates the preview buttons, map viewer, legend, title and subtitle
        settings, print previews and font dialogs.
        """
        self.Caption = "PrintPreview - TatukGIS DK Sample"
        self.ClientWidth = 592
        self.ClientHeight = 488

        # -----------------------------------------------------------------
        # Toolbar: preview buttons
        # -----------------------------------------------------------------
        self.ToolBar1 = pdk.TGIS_PvlPanel(self.Context)
        self.ToolBar1.Place(592, 29, None, 0, None, 0)

        self.Button2 = pdk.TGIS_PvlButton(self.ToolBar1.Context)
        self.Button2.Place(220, 25, None, 0, None, 2)
        self.Button2.Caption = "TGIS_PvlControlPrintPreviewSimple"
        self.Button2.OnClick = self.Button2_click

        self.Button1 = pdk.TGIS_PvlButton(self.ToolBar1.Context)
        self.Button1.Place(200, 25, None, 220, None, 2)
        self.Button1.Caption = "TGIS_PvlControlPrintPreview"
        self.Button1.OnClick = self.Button1_click

        # -----------------------------------------------------------------
        # Map viewer and its legend
        # -----------------------------------------------------------------
        self.GIS = pdk.TGIS_ViewerWnd(self.Context)
        self.GIS.Place(217, 169, None, 192, None, 40)

        self.GIS_ControlLegend1 = pdk.TGIS_PvlControlLegend(self.Context)
        self.GIS_ControlLegend1.Place(177, 169, None, 8, None, 40)
        self.GIS_ControlLegend1.Mode = pdk.TGIS_ControlLegendMode().Layers
        self.GIS_ControlLegend1.GIS_Viewer = self.GIS

        # -----------------------------------------------------------------
        # Print title
        # -----------------------------------------------------------------
        self.lbPrintTitle = pdk.TGIS_PvlLabel(self.Context)
        self.lbPrintTitle.Place(169, 15, None, 416, None, 40)
        self.lbPrintTitle.Caption = "Print title:"

        self.edPrintTitle = pdk.TGIS_PvlEdit(self.Context)
        self.edPrintTitle.Place(169, 21, None, 416, None, 56)
        self.edPrintTitle.Text = "Title"
        self.edPrintTitle.OnChange = self.edPrintTitle_change

        self.btTitleFont = pdk.TGIS_PvlButton(self.Context)
        self.btTitleFont.Place(67, 21, None, 416, None, 80)
        self.btTitleFont.Caption = "Font"
        self.btTitleFont.Hint = "define title font"
        self.btTitleFont.OnClick = self.btTitleFont_click

        # -----------------------------------------------------------------
        # Print subtitle
        # -----------------------------------------------------------------
        self.lbPrintSubtitle = pdk.TGIS_PvlLabel(self.Context)
        self.lbPrintSubtitle.Place(169, 15, None, 416, None, 112)
        self.lbPrintSubtitle.Caption = "Print subtitle:"

        self.edPrintSubTitle = pdk.TGIS_PvlEdit(self.Context)
        self.edPrintSubTitle.Place(169, 21, None, 416, None, 128)
        self.edPrintSubTitle.Text = "Subtitle"
        self.edPrintSubTitle.OnChange = self.edPrintSubTitle_change

        self.btSubTitleFont = pdk.TGIS_PvlButton(self.Context)
        self.btSubTitleFont.Place(67, 21, None, 416, None, 160)
        self.btSubTitleFont.Caption = "Font"
        self.btSubTitleFont.Hint = "define subtitle font"
        self.btSubTitleFont.OnClick = self.btSubTitleFont_click

        # -----------------------------------------------------------------
        # Standard print: switches the custom PrintPage layout off
        # -----------------------------------------------------------------
        self.chkStandardPrint = pdk.TGIS_PvlCheckBox(self.Context)
        self.chkStandardPrint.Place(120, 17, None, 416, None, 192)
        self.chkStandardPrint.Caption = "Standard print"
        self.chkStandardPrint.OnChange = self.chkStandardPrint_change

        # -----------------------------------------------------------------
        # Print previews: embedded control and preview window
        # -----------------------------------------------------------------
        self.GIS_ControlPrintPreview1 = \
            pdk.TGIS_PvlControlPrintPreview(self.Context)
        self.GIS_ControlPrintPreview1.Place(576, 257, None, 8, None, 215)
        self.GIS_ControlPrintPreview1.GIS_Viewer = self.GIS

        self.GIS_ControlPrintPreviewSimple1 = \
            pdk.TGIS_PvlControlPrintPreviewSimple(self.Context)
        self.GIS_ControlPrintPreviewSimple1.GIS_Viewer = self.GIS

        # -----------------------------------------------------------------
        # Font dialogs for the title and the subtitle
        # -----------------------------------------------------------------
        self.dlgFontT = FontDialog(self)
        self.dlgFontT.OnApply = self.dlgFontT_apply
        self.dlgFontST = FontDialog(self)
        self.dlgFontST.OnApply = self.dlgFontST_apply


# =============================================================================
# Platform specific (Python / PVL): FontDialog
#
# PVL has no font dialog, so a simple one is built from PVL controls: font
# family, style, size, strikeout, underline, color, sample text and
# OK / Cancel / Apply buttons.
# =============================================================================

class FontDialog(pdk.TGIS_PvlModalForm):
    """
    Modal font dialog built from PVL controls.

    The selected font is available in the Font attribute (TGIS_Font), the
    same type as TitleFont and SubtitleFont of the print manager.
    """

    SIZES = (8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 24, 26, 28, 36, 48, 72)

    STYLE_REGULAR = "Regular"
    STYLE_ITALIC = "Italic"
    STYLE_BOLD = "Bold"
    STYLE_BOLD_ITALIC = "Bold Italic"

    def __init__(self, _owner):
        """
        Creates the dialog controls.
        """
        self.Caption = "Font"
        self.ClientWidth = 430
        self.ClientHeight = 250

        # edited font; read it after Execute() returns True or in OnApply
        self.Font = pdk.TGIS_Font()

        # optional handler of the Apply button: handler(_sender)
        self.OnApply = None

        # True while font_to_controls() fills the controls
        self._loading = False

        # -----------------------------------------------------------------
        # Font family
        # -----------------------------------------------------------------
        self.lblFont = pdk.TGIS_PvlLabel(self.Context)
        self.lblFont.Place(200, 15, None, 10, None, 8)
        self.lblFont.Caption = "Font:"

        self.cmbFont = pdk.TGIS_PvlComboBox(self.Context)
        self.cmbFont.Place(200, 22, None, 10, None, 26)
        # the list returned by GetAllFonts() is owned by the caller
        fonts = self.Context.GetAllFonts()
        self.cmbFont.BeginUpdate()
        try:
            for i in range(fonts.Count):
                self.cmbFont.ItemsAdd(fonts[i])
        finally:
            self.cmbFont.EndUpdate()
            fonts.Free()
        self.cmbFont.Sorted = True
        self.cmbFont.OnChange = self.control_change

        # -----------------------------------------------------------------
        # Font style
        # -----------------------------------------------------------------
        self.lblStyle = pdk.TGIS_PvlLabel(self.Context)
        self.lblStyle.Place(110, 15, None, 220, None, 8)
        self.lblStyle.Caption = "Font style:"

        self.cmbStyle = pdk.TGIS_PvlComboBox(self.Context)
        self.cmbStyle.Place(110, 22, None, 220, None, 26)
        for style in (self.STYLE_REGULAR, self.STYLE_ITALIC,
                      self.STYLE_BOLD, self.STYLE_BOLD_ITALIC):
            self.cmbStyle.ItemsAdd(style)
        self.cmbStyle.OnChange = self.control_change

        # -----------------------------------------------------------------
        # Font size
        # -----------------------------------------------------------------
        self.lblSize = pdk.TGIS_PvlLabel(self.Context)
        self.lblSize.Place(70, 15, None, 350, None, 8)
        self.lblSize.Caption = "Size:"

        self.cmbSize = pdk.TGIS_PvlComboBox(self.Context)
        self.cmbSize.Place(70, 22, None, 350, None, 26)
        self.cmbSize.OnChange = self.control_change

        # -----------------------------------------------------------------
        # Effects: strikeout, underline and color
        # -----------------------------------------------------------------
        self.gbEffects = pdk.TGIS_PvlGroupBox(self.Context)
        self.gbEffects.Place(200, 120, None, 10, None, 62)
        self.gbEffects.Caption = "Effects"

        self.chkStrikeout = pdk.TGIS_PvlCheckBox(self.gbEffects.Context)
        self.chkStrikeout.Place(170, 17, None, 10, None, 24)
        self.chkStrikeout.Caption = "Strikeout"
        self.chkStrikeout.OnChange = self.control_change

        self.chkUnderline = pdk.TGIS_PvlCheckBox(self.gbEffects.Context)
        self.chkUnderline.Place(170, 17, None, 10, None, 50)
        self.chkUnderline.Caption = "Underline"
        self.chkUnderline.OnChange = self.control_change

        self.lblColor = pdk.TGIS_PvlLabel(self.gbEffects.Context)
        self.lblColor.Place(45, 15, None, 10, None, 85)
        self.lblColor.Caption = "Color:"

        self.pColor = pdk.TGIS_PvlColorPreview(self.gbEffects.Context)
        self.pColor.Place(60, 21, None, 60, None, 82)
        self.pColor.Hint = "click to change the font color"
        self.pColor.OnClick = self.pColor_click

        # -----------------------------------------------------------------
        # Sample text rendered with the selected font
        # -----------------------------------------------------------------
        self.gbSample = pdk.TGIS_PvlGroupBox(self.Context)
        self.gbSample.Place(200, 120, None, 220, None, 62)
        self.gbSample.Caption = "Sample"

        self.lblSample = pdk.TGIS_PvlLabel(self.gbSample.Context)
        self.lblSample.Place(180, 90, None, 10, None, 22)
        self.lblSample.Caption = "AaBbYyZz"

        # -----------------------------------------------------------------
        # Buttons
        # ShowModal(proc, False) used by Execute() does not place the OK and
        # Cancel buttons, so they are placed here. Apply takes the place of
        # the Help button.
        # -----------------------------------------------------------------
        ctx = self.Context
        bottom = self.ClientHeight - self.BtnCancel.Height - ctx.VMargin

        self.BtnHelp.Visible = False
        self.BtnCancel.Place(75, 0, None, -ctx.HMargin, None, bottom)
        self.BtnOK.Place(75, 0, self.BtnCancel, -ctx.HSpace, None, bottom)

        self.btnApply = pdk.TGIS_PvlButton(self.Context)
        self.btnApply.Place(75, 0, None, ctx.HMargin, None, bottom)
        self.btnApply.Caption = "Apply"
        self.btnApply.OnClick = self.btnApply_click

    def Execute(self):
        """
        Shows the dialog filled from Font.

        Returns True when the user presses OK; Font then holds the selected
        font.
        """
        self.font_to_controls()
        # ShowModal(proc, False) does not free the form when it closes, so
        # the dialog can be shown again; proc gets the modal result before
        # ShowModal returns.
        self.modal_result = pdk.TGIS_PvlModalResult().Cancel
        self.ShowModal(self.modal_done, False)
        if self.modal_result != pdk.TGIS_PvlModalResult().OK:
            return False
        self.controls_to_font()
        return True

    def modal_done(self, _modal_result):
        """
        ShowModal callback - stores the modal result for Execute().
        """
        self.modal_result = _modal_result

    def control_change(self, _sender):
        """
        Refreshes the sample text when any font option changes.
        """
        if self._loading:
            return
        self.update_sample()

    def pColor_click(self, _sender):
        """
        Picks the font color in the TatukGIS color dialog.
        """
        dlg = pdk.TGIS_ControlColor(self)
        dlg.Color = self.pColor.Color
        if dlg.Execute() != pdk.TGIS_PvlModalResult().OK:
            return
        self.pColor.Color = dlg.Color
        self.update_sample()

    def btnApply_click(self, _sender):
        """
        Stores the selection in Font and calls OnApply. The dialog stays open.
        """
        self.controls_to_font()
        if self.OnApply is not None:
            self.OnApply(self)

    def selected_style(self):
        """
        Returns the font style list (TGIS_FontStyle) selected in the controls.
        """
        fs = pdk.TGIS_FontStyle()
        style = []
        text = self.cmbStyle.Text
        if text in (self.STYLE_BOLD, self.STYLE_BOLD_ITALIC):
            style.append(fs.Bold)
        if text in (self.STYLE_ITALIC, self.STYLE_BOLD_ITALIC):
            style.append(fs.Italic)
        if self.chkUnderline.Checked:
            style.append(fs.Underline)
        if self.chkStrikeout.Checked:
            style.append(fs.StrikeOut)
        return style

    def selected_size(self):
        """
        Returns the selected font size, or the current one if the text is not
        a number.
        """
        try:
            return int(self.cmbSize.Text)
        except ValueError:
            return self.Font.Size

    def font_to_controls(self):
        """
        Fills the dialog controls from Font.
        """
        fs = pdk.TGIS_FontStyle()
        self._loading = True
        try:
            idx = self.cmbFont.IndexOf(self.Font.Name)
            if idx < 0:
                self.cmbFont.ItemsAdd(self.Font.Name)
                idx = self.cmbFont.IndexOf(self.Font.Name)
            self.cmbFont.ItemIndex = idx

            style = list(self.Font.Style)
            bold = fs.Bold in style
            italic = fs.Italic in style
            if bold and italic:
                self.cmbStyle.ItemIndex = 3
            elif bold:
                self.cmbStyle.ItemIndex = 2
            elif italic:
                self.cmbStyle.ItemIndex = 1
            else:
                self.cmbStyle.ItemIndex = 0
            self.chkUnderline.Checked = fs.Underline in style
            self.chkStrikeout.Checked = fs.StrikeOut in style

            # add the current size if it is not on the list
            sizes = sorted(set(self.SIZES) | {self.Font.Size})
            self.cmbSize.ItemsClear()
            for size in sizes:
                self.cmbSize.ItemsAdd(str(size))
            self.cmbSize.ItemIndex = sizes.index(self.Font.Size)

            self.pColor.Color = self.Font.Color
        finally:
            self._loading = False
        self.update_sample()

    def controls_to_font(self):
        """
        Stores the selection made in the dialog controls in Font.
        """
        self.Font.Name = self.cmbFont.Text
        self.Font.Size = self.selected_size()
        self.Font.Style = self.selected_style()
        self.Font.Color = self.pColor.Color

    def update_sample(self):
        """
        Shows the sample text in the selected font.
        """
        self.lblSample.FontFamily = self.cmbFont.Text
        self.lblSample.FontSize = self.selected_size()
        self.lblSample.FontStyle = self.selected_style()
        self.lblSample.FontColor = self.pColor.Color


def main():
    """
    Application entry point.
    Creates the fixed-size form, makes it visible, then enters the PDK event
    loop. RunPvl() blocks until the form is closed.
    """
    frm = PrintPreviewForm(
        None,
        pdk.TGIS_PvlBorderStyle().Fixed,
        [pdk.TGIS_PvlBorderIcon().SystemMenu, pdk.TGIS_PvlBorderIcon().Minimize]
    )
    frm.Show()
    pdk.RunPvl(frm)


if __name__ == '__main__':
    main()
