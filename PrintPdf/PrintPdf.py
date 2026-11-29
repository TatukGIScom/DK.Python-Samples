# =============================================================================
# This source code is a part of TatukGIS Developer Kernel.
# =============================================================================
#
# PrintPdf Sample - Python (PDK / PvlForm)
#
# Demonstrates how to print the map to a PDF file, from a one-call export of
# the viewer to custom and multi-page layouts.
#
# Key concepts shown:
#   - TGIS_ViewerWnd.PrintPdf - exports the current map view in one call.
#   - TGIS_PrintManagerUniversal.PrintPdf - prints with the standard layout.
#   - TGIS_TemplatePrint - prints a page layout defined in a .tpl template.
#   - PrintPageEvent - draws a custom page with the map, legend, scale bar,
#     page number, title and subtitle.
#   - BeforePrintPageEvent - chooses a different layout for each page of
#     a multi-page document.
#   - Printing TGIS_PvlControlLegend and TGIS_PvlControlScale on the page
#     with DrawControl.
#
# Layout:
#   Top:    [Full Extent] [Zoom Mode] [Drag Mode]
#   Left:   export options and the Print button
#   Center: map viewer with a scale bar
#   Right:  legend
#   Bottom: path of the last generated PDF
# =============================================================================

import os

import tatukgis_pdk as pdk


class PrintPdfForm(pdk.TGIS_PvlForm):
    """
    Main application window for the PrintPdf sample.

    Inherits from TGIS_PvlForm which provides the cross-platform windowing
    surface used by the TatukGIS Python PDK.
    """

    def __init__(self, _owner):
        """
        Creates the form controls and opens the sample project.
        """
        self.create_controls()
        self.form_create(self)

    # =========================================================================
    # Sample code
    # =========================================================================

    def btnDrag_click(self, _sender):
        """
        Switches the viewer to Drag (pan) mode.
        """
        self.GIS.Mode = pdk.TGIS_ViewerMode().Drag

    def btnFullExtent_click(self, _sender):
        """
        Zooms the viewer to the extent of all loaded layers.
        """
        self.GIS.FullExtent()

    def btnZoom_click(self, _sender):
        """
        Switches the viewer to Zoom mode - drag a rectangle to zoom in.
        """
        self.GIS.Mode = pdk.TGIS_ViewerMode().Zoom

    def form_create(self, _sender):
        """
        Opens the Poland sample project when the form is created.
        """
        # open a file
        self.GIS.Open(
            pdk.TGIS_Utils.GisSamplesDataDirDownload() +
            "/World/Countries/Poland/DCW/poland.ttkproject"
        )
        # last generated PDF, used as the initial name in the save dialog
        self.PdfFileName = ""

    def PrintPdf_click(self, _sender):
        """
        Asks for the output file and prints the map to PDF using the export
        option selected in the radio group.

        The page size is A4 given in points (1/72 inch).
        """
        dlg = pdk.TGIS_PvlSaveDialog(self.Context)

        # choose a file
        dlg.Filter = "Pdf files (*.pdf)|*.pdf"
        dlg.FileName = self.PdfFileName

        if not self.execute_save_dialog(dlg, ".pdf"):
            return
        self.PdfFileName = dlg.FileName
        self.lblStatus.Caption = self.PdfFileName

        # all PrintPdf methods below
        # have its versions with a stream instead of file name
        item_index = self.radio_group_item_index()
        if item_index == 0:
            # GIS.PrintPdf
            self.GIS.PrintPdf(self.PdfFileName,
                              210 * 72 / 25.4,
                              297 * 72 / 25.4)

        elif item_index == 1:
            # standard print
            pm = pdk.TGIS_PrintManagerUniversal()
            pm.PrintPdf(self.GIS, self.PdfFileName,
                        210 * 72 / 25.4,
                        297 * 72 / 25.4)

        elif item_index == 2:
            # template
            tp = pdk.TGIS_TemplatePrint()
            tp.TemplatePath = (pdk.TGIS_Utils.GisSamplesDataDirDownload() +
                               "Samples/PrintTemplate/printtemplate.tpl")
            tp.GIS_Viewer(1, self.GIS)
            tp.GIS_ViewerExtent(1, self.GIS.VisibleExtent)
            tp.GIS_ViewerScale(1, 0)
            tp.GIS_Scale(1, self.GISScale)
            tp.GIS_Legend(1, self.GISLegend)
            tp.Text(1, "Title Title")
            tp.Text(2, "Copyright")

            pm = pdk.TGIS_PrintManagerUniversal()
            pm.Template = tp
            pm.PrintPdf(self.GIS, self.PdfFileName,
                        210 * 72 / 25.4,
                        297 * 72 / 25.4)

        elif item_index == 3:
            # PrintPage event
            pm = pdk.TGIS_PrintManagerUniversal()
            # PrintPage for custom paint
            pm.PrintPageEvent = self.PrintPage
            pm.PrintPdf(self.GIS, self.PdfFileName,
                        210 * 72 / 25.4,
                        297 * 72 / 25.4)

        elif item_index == 4:
            # multi-page: mix of different scenarios
            pm = pdk.TGIS_PrintManagerUniversal()
            # BeforePrintPage defines the way a page will be printed
            pm.BeforePrintPageEvent = self.BeforePrintPage
            pm.PrintPdf(self.GIS, self.PdfFileName,
                        210 * 72 / 25.4,
                        297 * 72 / 25.4)

    def BeforePrintPage(self, _sender, _printmanager, _lastpage):
        """
        BeforePrintPageEvent handler of the multi-page print.

        Called before each page; page 1 is drawn in the PrintPage event,
        page 2 uses the standard layout and page 3 a template.
        _lastpage is a VarParameter - set its Value to True to end the print
        job after the current page.
        """
        pm = _printmanager
        pr = pm.Printer

        if pr.PageNumber == 1:
            # prepare first page: PrintPage event
            pm.Template = None
            pm.PrintPageEvent = self.PrintPage
        elif pr.PageNumber == 2:
            # prepare second page: standard print
            pm.Template = None
            pm.PrintPageEvent = None
        elif pr.PageNumber == 3:
            # prepare third page: ttktemplate
            tp = pdk.TGIS_TemplatePrint()
            tp.TemplatePath = (pdk.TGIS_Utils.GisSamplesDataDirDownload() +
                               "Samples/PrintTemplate/printtemplate.tpl")
            tp.GIS_Viewer(1, self.GIS)
            tp.GIS_ViewerExtent(1, self.GIS.VisibleExtent)
            tp.GIS_ViewerScale(1, self.GIS.ScaleAsFloat)
            tp.GIS_Scale(1, self.GISScale)
            tp.GIS_Legend(1, self.GISLegend)
            tp.Text(1, "Page %d" % pr.PageNumber)
            tp.Text(2, tp.TemplatePath)
            pm.Template = tp
            pm.PrintPageEvent = None

        if pr.PageNumber >= 3:
            _lastpage.Value = True
        else:
            _lastpage.Value = False

    def PrintPage(self, _sender, _printmanager, _lastpage):
        """
        PrintPageEvent handler that draws the whole page.

        Draws the legend panel on the right, the map with a scale bar on the
        left, and the page number, title and subtitle at the top.
        Sizes are converted to printer pixels with PPI and TwipsToX/Y.
        """
        pm = _printmanager
        pr = pm.Printer
        rd = pr.Renderer

        def inch(_value):
            return round(_value * pr.PPI)

        rd.CanvasBrush.Color = pdk.TGIS_Color.Black
        rd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid

        r = pdk.TRect()
        r.Left = 0
        r.Top = inch(0.5)
        r.Right = pr.PageWidth
        r.Bottom = pr.PageHeight

        # right panel
        r.Left = r.Right - pr.TwipsToX(2 * 1440)
        rd.CanvasBrush.Color = pdk.TGIS_Color.Gray
        rd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid
        rd.CanvasPen.Style = pdk.TGIS_PenStyle().Clear
        rd.CanvasDrawRectangle(r)

        r.Left = r.Left - inch(0.1)
        r.Top = r.Top - inch(0.1)
        r.Right = r.Right - inch(0.1)
        r.Bottom = r.Bottom - inch(0.1)
        rd.CanvasBrush.Color = pdk.TGIS_Color.White
        rd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid
        rd.CanvasPen.Color = pdk.TGIS_Color.Black
        rd.CanvasPen.Style = pdk.TGIS_PenStyle().Solid
        rd.CanvasPen.Width = rd.TwipsToPoints(20)
        rd.CanvasDrawRectangle(r)

        # legend
        r.Left = r.Left + 1
        r.Top = r.Top + 1
        r.Right = r.Right - 1
        r.Bottom = r.Bottom - 1
        pm.DrawControl(self.GISLegend, r)

        r.Left = inch(0.1)
        r.Top = inch(0.5)
        r.Right = pr.PageWidth
        r.Bottom = pr.PageHeight

        # left panel
        r.Right = r.Right - pr.TwipsToX(2 * 1440) - inch(0.2)
        rd.CanvasBrush.Color = pdk.TGIS_Color.Gray
        rd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid
        rd.CanvasPen.Style = pdk.TGIS_PenStyle().Clear
        rd.CanvasDrawRectangle(r)
        # for future use (a copy - plain assignment would share the TRect)
        r1 = pdk.TRect(r.Left, r.Top, r.Right, r.Bottom)

        r.Left = r.Left - inch(0.1)
        r.Top = r.Top - inch(0.1)
        r.Right = r.Right - inch(0.1)
        r.Bottom = r.Bottom - inch(0.1)
        rd.CanvasBrush.Color = pdk.TGIS_Color.White
        rd.CanvasBrush.Style = pdk.TGIS_BrushStyle().Solid
        rd.CanvasPen.Color = pdk.TGIS_Color.Black
        rd.CanvasPen.Style = pdk.TGIS_PenStyle().Solid
        rd.CanvasPen.Width = rd.TwipsToPoints(20)
        rd.CanvasDrawRectangle(r)

        # map
        r.Left = r.Left + 1
        r.Top = r.Top + 1
        r.Right = r.Right - 1
        r.Bottom = r.Bottom - 1
        scale = pdk.VarParameter()
        scale.Value = 0.0
        pm.DrawMap(self.GIS, self.GIS.Extent, r, scale)

        # scale
        r.Left = r.Left + inch(0.5)
        r.Top = r.Bottom - inch(1.0)
        r.Right = r.Left + inch(3.0)
        r.Bottom = r.Bottom - inch(0.5)
        pm.DrawControl(self.GISScale, r)

        # page number
        rd.CanvasBrush.Color = pdk.TGIS_Color.White
        rd.CanvasFont.Color = pdk.TGIS_Color.Black
        rd.CanvasFont.Name = "Arial"
        rd.CanvasFont.Size = 12
        s = "Page %d" % pr.PageNumber
        pt = rd.CanvasTextExtent(s)
        r.Left = pr.TwipsToX(720)
        r.Top = r1.Top + pr.TwipsToY(720)
        r.Right = r.Left + pt.X
        r.Bottom = r.Top + pt.Y
        rd.CanvasDrawText(r, s)

        # title
        pm.Title = "Print Title"
        s = pm.Title
        rd.CanvasFont.Assign(pm.TitleFont)
        pt = rd.CanvasTextExtent(pm.Title)
        r.Left = round((r1.Right - r1.Left) / 2) - round(pt.X / 2)
        r.Top = r1.Top + pr.TwipsToY(720)
        r.Right = r.Left + pt.X
        r.Bottom = r.Top + pt.Y
        rd.CanvasDrawText(r, s)
        h = r.Height

        # subtitle
        pm.Subtitle = "Print Subtitle"
        s = pm.Subtitle
        rd.CanvasFont.Assign(pm.SubtitleFont)
        pt = rd.CanvasTextExtent(pm.Subtitle)
        r.Left = round((r1.Right - r1.Left) / 2) - round(pt.X / 2)
        r.Top = r1.Top + pr.TwipsToY(720) + h + pr.TwipsToY(200)
        r.Right = r.Left + pt.X
        r.Bottom = r.Top + pt.Y
        rd.CanvasDrawText(r, s)

        if pr.PageNumber >= 2:
            _lastpage.Value = True
        else:
            _lastpage.Value = False

    # =========================================================================
    # Platform specific (Python / PVL)
    # =========================================================================

    def create_controls(self):
        """
        Creates the toolbar, export options, legend, map viewer, scale bar
        and status bar.
        """
        self.Caption = "PrintPdf - TatukGIS DK Sample"
        self.ClientWidth = 684
        self.ClientHeight = 461

        # -----------------------------------------------------------------
        # Toolbar: Full Extent, Zoom Mode, Drag Mode
        # -----------------------------------------------------------------
        self.ToolBar1 = pdk.TGIS_PvlPanel(self.Context)
        self.ToolBar1.Height = 29
        self.ToolBar1.Align = "Top"

        self.ImageList1 = pdk.TGIS_PvlIconsList(self.Context)
        icons_path = os.path.dirname(os.path.abspath(__file__))
        self.ImageList1.Add(os.path.join(icons_path, "FullExtent.png"))
        self.ImageList1.Add(os.path.join(icons_path, "Zoom.png"))
        self.ImageList1.Add(os.path.join(icons_path, "Drag.png"))

        self.btnFullExtent = pdk.TGIS_PvlIconButton(self.ToolBar1.Context)
        self.btnFullExtent.Place(23, 22, None, 3, None, 3)
        self.btnFullExtent.IconsList = self.ImageList1
        self.btnFullExtent.IconSize = 16
        self.btnFullExtent.IconIndex = 0
        self.btnFullExtent.Hint = "Full Extent"
        self.btnFullExtent.OnClick = self.btnFullExtent_click

        self.btnZoom = pdk.TGIS_PvlIconButton(self.ToolBar1.Context)
        self.btnZoom.Place(23, 22, self.btnFullExtent, 3, None, 3)
        self.btnZoom.IconsList = self.ImageList1
        self.btnZoom.IconSize = 16
        self.btnZoom.IconIndex = 1
        self.btnZoom.Hint = "Zoom Mode"
        self.btnZoom.OnClick = self.btnZoom_click

        self.btnDrag = pdk.TGIS_PvlIconButton(self.ToolBar1.Context)
        self.btnDrag.Place(23, 22, self.btnZoom, 3, None, 3)
        self.btnDrag.IconsList = self.ImageList1
        self.btnDrag.IconSize = 16
        self.btnDrag.IconIndex = 2
        self.btnDrag.Hint = "Drag Mode"
        self.btnDrag.OnClick = self.btnDrag_click

        # -----------------------------------------------------------------
        # Status bar: path of the last generated PDF
        # -----------------------------------------------------------------
        self.StatusBar1 = pdk.TGIS_PvlPanel(self.Context)
        self.StatusBar1.Height = 19
        self.StatusBar1.Align = "Bottom"

        self.lblStatus = pdk.TGIS_PvlLabel(self.StatusBar1.Context)
        self.lblStatus.Place(670, 17, None, 4, None, 1)
        self.lblStatus.Anchors = (pdk.TGIS_PvlAnchor().Left,
                                  pdk.TGIS_PvlAnchor().Top,
                                  pdk.TGIS_PvlAnchor().Right)
        self.lblStatus.Caption = ""

        # -----------------------------------------------------------------
        # Left panel: export options and the Print button
        # -----------------------------------------------------------------
        self.Panel1 = pdk.TGIS_PvlPanel(self.Context)
        self.Panel1.Width = 170
        self.Panel1.Align = "Left"

        # radio buttons with the same Group work as a radio group
        self.RadioGroup1 = pdk.TGIS_PvlGroupBox(self.Panel1.Context)
        self.RadioGroup1.Place(150, 200, None, 10, None, 50)
        self.RadioGroup1.Caption = ""

        self.RadioGroup1Items = []
        for i, caption in enumerate(("GIS.PrintPdf",
                                     "Standard print",
                                     "Print a template",
                                     "Using PrintPage event",
                                     "Multi-page print")):
            rb = pdk.TGIS_PvlRadioButton(self.RadioGroup1.Context)
            rb.Place(142, 17, None, 6, None, 22 + i * 36)
            rb.Caption = caption
            rb.Group = "RadioGroup1"
            self.RadioGroup1Items.append(rb)
        self.RadioGroup1Items[0].Checked = True

        self.PrintPdf = pdk.TGIS_PvlButton(self.Panel1.Context)
        self.PrintPdf.Place(85, 25, None, 40, None, 270)
        self.PrintPdf.Caption = "Print"
        self.PrintPdf.OnClick = self.PrintPdf_click

        # -----------------------------------------------------------------
        # Legend (right) - also printed on the PDF pages
        # -----------------------------------------------------------------
        self.GISLegend = pdk.TGIS_PvlControlLegend(self.Context)
        self.GISLegend.Width = 120
        self.GISLegend.Align = "Right"

        # -----------------------------------------------------------------
        # Map viewer (fills the remaining space)
        # -----------------------------------------------------------------
        self.GIS = pdk.TGIS_ViewerWnd(self.Context)
        self.GIS.Align = "Client"
        self.GIS.Mode = pdk.TGIS_ViewerMode().Zoom

        self.GISLegend.GIS_Viewer = self.GIS

        # -----------------------------------------------------------------
        # Scale bar over the map - also printed on the PDF pages
        # -----------------------------------------------------------------
        self.GISScale = pdk.TGIS_PvlControlScale(self.Context)
        self.GISScale.Place(185, 40, None, 180, None, 392)
        self.GISScale.GIS_Viewer = self.GIS

    def radio_group_item_index(self):
        """
        Returns the index of the checked export option, or -1 if none.
        """
        for i, rb in enumerate(self.RadioGroup1Items):
            if rb.Checked:
                return i
        return -1

    def execute_save_dialog(self, _dlg, _default_ext):
        """
        Shows the save dialog, adds the default extension and asks before
        replacing an existing file.

        Returns True when a file was selected; _dlg.FileName holds its path.
        """
        while True:
            if _dlg.Execute() != pdk.TGIS_PvlModalResult().OK:
                return False

            file_name = _dlg.FileName
            if not file_name:
                return False

            if not os.path.splitext(file_name)[1]:
                file_name += _default_ext
            _dlg.FileName = file_name

            if not os.path.exists(file_name):
                return True
            dlg_confirm = pdk.TGIS_PvlOptionDialog(self.Context)
            dlg_confirm.Text = (os.path.basename(file_name) +
                                " already exists.\nDo you want to replace it?")
            if dlg_confirm.Execute() == pdk.TGIS_PvlModalResult().Yes:
                return True


def main():
    """
    Application entry point.
    Creates the form, makes it visible, then enters the PDK event loop.
    RunPvl() blocks until the form is closed.
    """
    frm = PrintPdfForm(None)
    frm.Show()
    pdk.RunPvl(frm)


if __name__ == '__main__':
    main()
