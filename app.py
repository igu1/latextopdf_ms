from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import subprocess
import tempfile
import pathlib
import shutil
import io
import logging

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def compile_latex_to_pdf(latex_source: str, engine: str = "pdflatex") -> bytes:
    """
    Compile LaTeX source to PDF and return PDF bytes.
    
    Args:
        latex_source: LaTeX source code as string
        engine: LaTeX engine to use (pdflatex, lualatex, xelatex)
    
    Returns:
        PDF file as bytes
    
    Raises:
        RuntimeError: If compilation fails
        ValueError: If invalid engine specified
    """
    valid_engines = {"pdflatex", "lualatex", "xelatex"}
    if engine not in valid_engines:
        raise ValueError(f"Engine must be one of {valid_engines}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = pathlib.Path(tmpdir)
        tex_file = tmpdir / "document.tex"
        
        tex_file.write_text(latex_source, encoding="utf-8")
        
        cmd = [
            engine,
            "-interaction=nonstopmode",
            "-halt-on-error",
            "document.tex",
        ]
        
        # Run compilation twice for references
        for i in range(2):
            proc = subprocess.run(
                cmd,
                cwd=tmpdir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=30
            )
            
            if proc.returncode != 0:
                error_msg = f"LaTeX compilation failed on run {i+1}:\n\n{proc.stdout}\n{proc.stderr}"
                logger.error(error_msg)
                raise RuntimeError(error_msg)
        
        pdf_file = tmpdir / "document.pdf"
        if not pdf_file.exists():
            raise RuntimeError("PDF was not generated.")
        
        return pdf_file.read_bytes()


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "latex-to-pdf"
    }), 200


@app.route('/convert', methods=['POST'])
def convert_latex_to_pdf():
    """
    Convert LaTeX source to PDF.
    
    Expected JSON body:
    {
        "latex": "LaTeX source code",
        "engine": "pdflatex" (optional, default: pdflatex)
    }
    
    Returns:
        PDF file as binary response
    """
    try:
        data = request.get_json()
        
        if not data or 'latex' not in data:
            return jsonify({
                "error": "Missing 'latex' field in request body"
            }), 400
        
        latex_source = data['latex']
        engine = data.get('engine', 'pdflatex')
        
        if not latex_source or not isinstance(latex_source, str):
            return jsonify({
                "error": "LaTeX source must be a non-empty string"
            }), 400
        
        logger.info(f"Converting LaTeX to PDF using {engine} engine")
        
        pdf_bytes = compile_latex_to_pdf(latex_source, engine)
        
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name='output.pdf'
        )
    
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        return jsonify({"error": str(e)}), 400
    
    except RuntimeError as e:
        logger.error(f"Compilation error: {str(e)}")
        return jsonify({"error": f"LaTeX compilation failed: {str(e)}"}), 422
    
    except subprocess.TimeoutExpired:
        logger.error("Compilation timeout")
        return jsonify({"error": "LaTeX compilation timed out"}), 408
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
