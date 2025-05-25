package com.example.fop;

import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.io.IOException;
import javax.xml.transform.Transformer;
import javax.xml.transform.TransformerFactory;
import javax.xml.transform.TransformerException;
import javax.xml.transform.sax.SAXResult;
import javax.xml.transform.stream.StreamSource;

import org.apache.fop.apps.FopFactory;
import org.apache.fop.apps.Fop;
import org.apache.fop.apps.MimeConstants;
import org.apache.fop.apps.FOPException;

public class FopConverter {

    static {
        try {
            System.loadLibrary("fop_jni");
        } catch (UnsatisfiedLinkError e) {
            System.err.println("FATAL: Native code library 'fop_jni' failed to load.\n" +
                               "Ensure it's in java.library.path or the current directory.\n" + e);
            // Depending on the application, you might throw an exception here or exit.
        }
    }

    public static boolean convertFOToPDF(String xmlPath, String xslPath, String pdfPath) {
        FopFactory fopFactory;
        OutputStream out = null;

        File xmlFile = new File(xmlPath);
        File xslFile = new File(xslPath);
        File pdfFile = new File(pdfPath);

        try {
            System.out.println("Java log: Starting XSL-FO to PDF conversion.");
            System.out.println("Java log: XML input: " + xmlFile.getAbsolutePath());
            System.out.println("Java log: XSL input: " + xslFile.getAbsolutePath());
            System.out.println("Java log: PDF output: " + pdfFile.getAbsolutePath());

            if (!xmlFile.exists() || !xmlFile.isFile()) {
                throw new FileNotFoundException("Input XML file not found or is not a file: " + xmlFile.getAbsolutePath());
            }
            if (!xslFile.exists() || !xslFile.isFile()) {
                throw new FileNotFoundException("Input XSL file not found or is not a file: " + xslFile.getAbsolutePath());
            }
            
            File parentDir = pdfFile.getParentFile();
            if (parentDir != null && !parentDir.exists()) {
                if (!parentDir.mkdirs()) {
                    // If mkdirs fails, FileOutputStream will likely throw an error, which will be caught.
                    System.err.println("Java Error: Could not create parent directory for PDF: " + parentDir.getAbsolutePath() + ". Conversion may fail.");
                }
            }

            fopFactory = FopFactory.newInstance(xmlFile.getParentFile().toURI());
            out = new FileOutputStream(pdfFile);

            Fop fop = fopFactory.newFop(MimeConstants.MIME_PDF, out);
            TransformerFactory factory = TransformerFactory.newInstance();
            StreamSource xslStreamSource = new StreamSource(xslFile);
            Transformer transformer = factory.newTransformer(xslStreamSource);
            StreamSource xmlStreamSource = new StreamSource(xmlFile);
            SAXResult res = new SAXResult(fop.getDefaultHandler());

            transformer.transform(xmlStreamSource, res);
            System.out.println("Java log: PDF conversion successful: " + pdfFile.getAbsolutePath());
            return true;

        } catch (FileNotFoundException e) {
            System.err.println("Java Error: File not found. Details: " + e.getMessage());
            // e.printStackTrace(System.err); // Optionally print stack trace
            return false;
        } catch (FOPException e) {
            System.err.println("Java Error: FOPException occurred during PDF generation. Details: " + e.getMessage());
            // e.printStackTrace(System.err); // FOPException often wraps other exceptions
            Throwable cause = e.getCause();
            if (cause != null) {
                System.err.println("Java Error: FOPException Caused by: " + cause.getClass().getName() + " - " + cause.getMessage());
            }
            return false;
        } catch (TransformerException e) {
            System.err.println("Java Error: TransformerException occurred during XSLT processing. Details: " + e.getMessage());
            // e.printStackTrace(System.err);
            Throwable cause = e.getCause();
            if (cause != null) {
                System.err.println("Java Error: TransformerException Caused by: " + cause.getClass().getName() + " - " + cause.getMessage());
            }
            return false;
        } catch (IOException e) {
            System.err.println("Java Error: IOException occurred. Details: " + e.getMessage());
            // e.printStackTrace(System.err);
            return false;
        } catch (Exception e) {
            System.err.println("Java Error: An unexpected error occurred in FopConverter.convertFOToPDF. Details: " + e.getClass().getName() + " - " + e.getMessage());
            // e.printStackTrace(System.err);
            return false;
        } finally {
            if (out != null) {
                try {
                    out.close();
                } catch (IOException e) {
                    System.err.println("Java Error: Failed to close output stream. Details: " + e.getMessage());
                }
            }
            System.out.println("Java log: Conversion process finished.");
        }
    }

    public static native int nativeConvertFOToPDF(String xmlFilePath, String xslFilePath, String pdfFilePath);

    public static void main(String[] args) {
        if (args.length < 3) {
            System.out.println("Usage: java com.example.fop.FopConverter <xmlFile> <xslFile> <pdfFile>");
            System.out.println("Example: java com.example.fop.FopConverter input.xml stylesheet.xsl output.pdf");
            
            System.out.println("\nNo arguments provided. Attempting to create dummy files for a test run...");
            try {
                File dummyXml = new File("dummy_input.xml");
                File dummyXsl = new File("dummy_stylesheet.xsl");

                try (FileOutputStream xmlFos = new FileOutputStream(dummyXml);
                     FileOutputStream xslFos = new FileOutputStream(dummyXsl)) {
                    
                    String xmlContent = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><project><name>Dummy Project</name><text>Hello FOP from a dummy XML!</text></project>";
                    xmlFos.write(xmlContent.getBytes());

                    String xslContent = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>" +
                                        "<xsl:stylesheet version=\"1.0\" xmlns:xsl=\"http://www.w3.org/1999/XSL/Transform\" xmlns:fo=\"http://www.w3.org/1999/XSL/Format\">" +
                                        "<xsl:template match=\"project\">" +
                                        "<fo:root xmlns:fo=\"http://www.w3.org/1999/XSL/Format\">" +
                                        "<fo:layout-master-set>" +
                                        "<fo:simple-page-master master-name=\"simpleA4\" page-height=\"29.7cm\" page-width=\"21cm\" margin-top=\"1cm\" margin-bottom=\"1cm\" margin-left=\"1cm\" margin-right=\"1cm\">" +
                                        "<fo:region-body margin-top=\"1cm\"/>" +
                                        "</fo:simple-page-master>" +
                                        "</fo:layout-master-set>" +
                                        "<fo:page-sequence master-reference=\"simpleA4\">" +
                                        "<fo:flow flow-name=\"xsl-region-body\">" +
                                        "<fo:block font-size=\"16pt\" font-family=\"sans-serif\" space-after.optimum=\"15pt\"><xsl:value-of select=\"name\"/></fo:block>" +
                                        "<fo:block font-size=\"12pt\" font-family=\"sans-serif\"><xsl:value-of select=\"text\"/></fo:block>" +
                                        "</fo:flow>" +
                                        "</fo:page-sequence>" +
                                        "</fo:root>" +
                                        "</xsl:template>" +
                                        "</xsl:stylesheet>";
                    xslFos.write(xslContent.getBytes());
                }
                System.out.println("Created dummy_input.xml and dummy_stylesheet.xsl.");
                
                boolean result = convertFOToPDF(dummyXml.getAbsolutePath(), dummyXsl.getAbsolutePath(), "dummy_output.pdf");
                System.out.println("Java direct conversion result: " + (result ? "SUCCESS" : "FAILURE"));

            } catch (IOException e) {
                System.err.println("Error creating dummy files for test: " + e.getMessage());
            }
            return;
        }
        
        String xmlFile = args[0];
        String xslFile = args[1];
        String pdfFile = args[2];
        
        System.out.println("Attempting conversion (Java directly)...");
        boolean result = convertFOToPDF(xmlFile, xslFile, pdfFile);
        System.out.println("Java direct conversion result: " + (result ? "SUCCESS" : "FAILURE"));
    }
}
