import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Dict, List, Optional, Set
from pathlib import Path

class ComprehensiveCOBOLParser:
    """
    Comprehensive COBOL parser integrated with your existing infrastructure.
    Handles all COBOL constructs and provides detailed modernization insights.
    """
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset parser state"""
        self.program_id = None
        self.author = None
        self.date_written = None
        self.files = []
        self.paragraphs = []
        self.performs = []
        self.calls = []
        self.data_items = []
        self.sql_statements = []
        self.cics_commands = []
        self.copy_statements = []
        self.features = []
        self.complexity_score = 0
        
    def parse(self, text: str) -> Dict:
        """Main parsing method that returns IR compatible with your system"""
        self.reset()
        
        # Preprocess text
        text = self.remove_comments(text)
        text = self.normalize_text(text)
        
        # Parse all components
        self.parse_identification_division(text)
        self.parse_environment_division(text)
        self.parse_data_division(text)
        self.parse_procedure_division(text)
        self.detect_features(text)
        self.calculate_complexity()
        
        # Return in your expected format
        return self.generate_ir()
    
    def remove_comments(self, text: str) -> str:
        """Remove COBOL comments"""
        lines = text.split('\n')
        cleaned = []
        in_comment_block = False
        
        for line in lines:
            # Check for comment indicators
            if len(line) > 6 and line[6] == '*':
                continue
            if line.strip().startswith('*>'):
                continue
            # Handle debugging lines (D in column 7)
            if len(line) > 6 and line[6] == 'D':
                continue
            cleaned.append(line)
        
        return '\n'.join(cleaned)
    
    def normalize_text(self, text: str) -> str:
        """Normalize COBOL text for parsing"""
        # Handle line continuations
        text = re.sub(r'-\s*\n\s*', '', text)
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        # Ensure periods have space after them
        text = re.sub(r'\.(?=[A-Z])', '. ', text)
        return text
    
    def parse_identification_division(self, text: str):
        """Parse IDENTIFICATION DIVISION"""
        # PROGRAM-ID (required)
        m = re.search(r"PROGRAM-ID\s*\.\s*([A-Z0-9_-]+)", text, re.IGNORECASE)
        if m:
            self.program_id = m.group(1).upper()
        
        # Optional metadata
        m = re.search(r"AUTHOR\s*\.\s*([^.]+)\.", text, re.IGNORECASE)
        if m:
            self.author = m.group(1).strip()
        
        m = re.search(r"DATE-WRITTEN\s*\.\s*([^.]+)\.", text, re.IGNORECASE)
        if m:
            self.date_written = m.group(1).strip()
    
    def parse_environment_division(self, text: str):
        """Parse ENVIRONMENT DIVISION - focus on files"""
        # SELECT statements
        select_pattern = r"SELECT\s+([A-Z0-9_-]+)\s+ASSIGN\s+TO\s+([^\s.]+)"
        for match in re.finditer(select_pattern, text, re.IGNORECASE):
            file_name = match.group(1).upper()
            assign_to = match.group(2)
            
            # Determine file type based on context
            file_type = "SEQUENTIAL"
            if re.search(rf"{file_name}.*?ORGANIZATION\s+IS\s+INDEXED", text, re.IGNORECASE):
                file_type = "INDEXED"
            elif re.search(rf"{file_name}.*?ORGANIZATION\s+IS\s+RELATIVE", text, re.IGNORECASE):
                file_type = "RELATIVE"
            elif re.search(rf"{file_name}.*?LINE\s+SEQUENTIAL", text, re.IGNORECASE):
                file_type = "LINE-SEQUENTIAL"
            
            self.files.append({
                "name": file_name,
                "type": file_type,
                "assign": assign_to
            })
    
    def parse_data_division(self, text: str):
        """Parse DATA DIVISION"""
        # FD entries
        fd_pattern = r"FD\s+([A-Z0-9_-]+)"
        for match in re.finditer(fd_pattern, text, re.IGNORECASE):
            fd_name = match.group(1).upper()
            # Update file type if found
            for f in self.files:
                if f["name"] == fd_name:
                    f["type"] = "FILE-FD"
                    break
            else:
                # FD without SELECT
                self.files.append({
                    "name": fd_name,
                    "type": "FILE-FD"
                })
        
        # SD (Sort Description) entries
        sd_pattern = r"SD\s+([A-Z0-9_-]+)"
        for match in re.finditer(sd_pattern, text, re.IGNORECASE):
            self.files.append({
                "name": match.group(1).upper(),
                "type": "SORT-FILE"
            })
        
        # Parse key data structures
        self.parse_working_storage(text)
    
    def parse_working_storage(self, text: str):
        """Parse WORKING-STORAGE section for key data items"""
        ws_match = re.search(
            r"WORKING-STORAGE\s+SECTION\s*\.(.*?)(?=PROCEDURE\s+DIVISION|LINKAGE\s+SECTION|LOCAL-STORAGE\s+SECTION|$)",
            text, re.IGNORECASE | re.DOTALL
        )
        
        if ws_match:
            ws_content = ws_match.group(1)
            
            # Count 01-level items (main data structures)
            level_01_items = re.findall(r"\b01\s+([A-Z0-9_-]+)", ws_content, re.IGNORECASE)
            for item in level_01_items:
                self.data_items.append({
                    "name": item.upper(),
                    "level": "01"
                })
            
            # Detect OCCURS (tables/arrays)
            if re.search(r"\bOCCURS\b", ws_content, re.IGNORECASE):
                self.features.append("tables")
            
            # Detect REDEFINES
            if re.search(r"\bREDEFINES\b", ws_content, re.IGNORECASE):
                self.features.append("redefines")
            
            # Detect 88-level items (condition names)
            if re.search(r"\b88\s+", ws_content):
                self.features.append("condition_names")
    
    def parse_procedure_division(self, text: str):
        """Parse PROCEDURE DIVISION"""
        proc_match = re.search(
            r"PROCEDURE\s+DIVISION(.*?)(?:$)",
            text, re.IGNORECASE | re.DOTALL
        )
        
        if not proc_match:
            return
        
        proc_content = proc_match.group(1)
        
        # Parse paragraphs
        self.parse_paragraphs(proc_content)
        
        # Parse all PERFORM types
        self.parse_all_performs(proc_content)
        
        # Parse CALL statements
        self.parse_calls(proc_content)
        
        # Parse embedded SQL
        self.parse_sql(proc_content)
        
        # Parse CICS
        self.parse_cics(proc_content)
        
        # Parse COPY statements
        self.parse_copy(proc_content)
    
    def parse_paragraphs(self, text: str):
        """
        Identifies paragraphs in PROCEDURE DIVISION by:
        1. Finding paragraph names (words followed by periods)
        2. Excluding division and section headers
        3. Counting only within PROCEDURE DIVISION
        """
        paragraphs = []
        in_procedure = False
        
        for line in text.split('\n'):
            line = line.strip().upper()
            
            # Check if we're in PROCEDURE DIVISION
            if 'PROCEDURE DIVISION' in line:
                in_procedure = True
                continue
                
            if not in_procedure:
                continue
                
            # Skip division and section headers
            if any(header in line for header in ['DIVISION', 'SECTION.']):
                continue
                
            # Look for paragraph names (word followed by period)
            if re.match(r'^[A-Z0-9-]+\.$', line):
                name = line.rstrip('.')
                paragraphs.append(name)
                
        return paragraphs
    
    def parse_all_performs(self, text: str):
        """Parse all PERFORM statement variations"""
        perform_targets = set()
        
        # Remove PERFORM...END-PERFORM blocks first to avoid double counting
        blocks = re.findall(
            r"PERFORM\s+(.*?)\s+END-PERFORM",
            text, re.IGNORECASE | re.DOTALL
        )
        
        for block in blocks:
            # Check if it's an inline PERFORM (no paragraph name)
            if not re.match(r"^[A-Z][A-Z0-9-]*(?:\s+THRU\s+[A-Z][A-Z0-9-]*)?$", block.strip(), re.IGNORECASE):
                perform_targets.add("INLINE-PERFORM")
            else:
                # Extract paragraph names from block
                names = re.findall(r"\b([A-Z][A-Z0-9-]*)\b", block)
                for name in names:
                    if name.upper() not in ["VARYING", "UNTIL", "TIMES", "FROM", "BY", "TO", "THRU", "THROUGH"]:
                        perform_targets.add(name.upper())
        
        # Now process single-line PERFORMs
        text_no_blocks = re.sub(
            r"PERFORM\s+.*?\s+END-PERFORM",
            "", text, flags=re.IGNORECASE | re.DOTALL
        )
        
        # PERFORM paragraph-name
        single_performs = re.findall(
            r"PERFORM\s+([A-Z][A-Z0-9-]*)(?:\s+THRU\s+([A-Z][A-Z0-9-]*))?",
            text_no_blocks, re.IGNORECASE
        )
        
        for perf in single_performs:
            perform_targets.add(perf[0].upper())
            if perf[1]:  # THRU clause
                perform_targets.add(perf[1].upper())
        
        # PERFORM VARYING
        if re.search(r"PERFORM\s+.*?\s+VARYING", text, re.IGNORECASE):
            self.features.append("perform_varying")
        
        # PERFORM TIMES
        if re.search(r"PERFORM\s+.*?\s+TIMES", text, re.IGNORECASE):
            self.features.append("perform_times")
        
        # PERFORM UNTIL
        if re.search(r"PERFORM\s+.*?\s+UNTIL", text, re.IGNORECASE):
            self.features.append("perform_until")
        
        # PERFORM WITH TEST
        if re.search(r"PERFORM\s+WITH\s+TEST", text, re.IGNORECASE):
            self.features.append("perform_with_test")
        
        self.performs = list(perform_targets)
    
    def parse_calls(self, text: str):
        """Parse CALL statements"""
        call_targets = []
        
        # Static CALLs (quoted program names)
        static_calls = re.findall(
            r"CALL\s+['\"]([A-Z0-9_-]+)['\"]",
            text, re.IGNORECASE
        )
        for call in static_calls:
            call_targets.append(call.upper())
        
        # Dynamic CALLs (variable names)
        dynamic_calls = re.findall(
            r"CALL\s+([A-Z][A-Z0-9_-]*)\b(?!['\"])",
            text, re.IGNORECASE
        )
        for call in dynamic_calls:
            if call.upper() not in ["USING", "GIVING", "RETURNING", "ON", "EXCEPTION", "OVERFLOW"]:
                call_targets.append(f"DYN:{call.upper()}")
        
        self.calls = call_targets
        
        if call_targets:
            self.features.append("subprograms")
    
    def parse_sql(self, text: str):
        """Parse embedded SQL"""
        sql_blocks = re.findall(
            r"EXEC\s+SQL(.*?)END-EXEC",
            text, re.IGNORECASE | re.DOTALL
        )
        
        for sql in sql_blocks:
            sql_type = "UNKNOWN"
            if re.search(r"\bSELECT\b", sql, re.IGNORECASE):
                sql_type = "SELECT"
            elif re.search(r"\bINSERT\b", sql, re.IGNORECASE):
                sql_type = "INSERT"
            elif re.search(r"\bUPDATE\b", sql, re.IGNORECASE):
                sql_type = "UPDATE"
            elif re.search(r"\bDELETE\b", sql, re.IGNORECASE):
                sql_type = "DELETE"
            elif re.search(r"\bDECLARE\b.*?\bCURSOR\b", sql, re.IGNORECASE):
                sql_type = "CURSOR"
            
            self.sql_statements.append(sql_type)
        
        if sql_blocks:
            self.features.append("embedded_sql")
    
    def parse_cics(self, text: str):
        """Parse CICS commands"""
        cics_blocks = re.findall(
            r"EXEC\s+CICS\s+(.*?)END-EXEC",
            text, re.IGNORECASE | re.DOTALL
        )
        
        for cics in cics_blocks:
            # Extract CICS command
            cmd_match = re.match(r"(\w+)", cics.strip())
            if cmd_match:
                self.cics_commands.append(cmd_match.group(1).upper())
        
        if cics_blocks:
            self.features.append("cics")
    
    def parse_copy(self, text: str):
        """Parse COPY statements"""
        copy_stmts = re.findall(
            r"COPY\s+([A-Z0-9_-]+)",
            text, re.IGNORECASE
        )
        
        for copy in copy_stmts:
            self.copy_statements.append(copy.upper())
        
        if copy_stmts:
            self.features.append("copybooks")
    
    def detect_features(self, text: str):
        """Detect additional COBOL features"""
        # String operations
        if re.search(r"\b(STRING|UNSTRING|INSPECT)\b", text, re.IGNORECASE):
            self.features.append("string_handling")
        
        # File I/O
        if re.search(r"\b(READ|WRITE|REWRITE|DELETE|START|OPEN|CLOSE)\b", text, re.IGNORECASE):
            self.features.append("file_io")
        
        # Arithmetic
        if re.search(r"\b(ADD|SUBTRACT|MULTIPLY|DIVIDE|COMPUTE)\b", text, re.IGNORECASE):
            self.features.append("arithmetic")
        
        # SORT/MERGE
        if re.search(r"\b(SORT|MERGE)\b", text, re.IGNORECASE):
            self.features.append("sort_merge")
        
        # Screen handling
        if re.search(r"\b(ACCEPT|DISPLAY)\b", text, re.IGNORECASE):
            self.features.append("screen_io")
        
        # EVALUATE (modern CASE statement)
        if re.search(r"\bEVALUATE\b.*?\bWHEN\b", text, re.IGNORECASE):
            self.features.append("evaluate")
        
        # GO TO (legacy flow control)
        if re.search(r"\b(GO\s+TO|GOTO)\b", text, re.IGNORECASE):
            self.features.append("goto")
        
        # SEARCH operations
        if re.search(r"\b(SEARCH|SEARCH\s+ALL)\b", text, re.IGNORECASE):
            self.features.append("table_search")
        
        # Report Writer
        if re.search(r"\b(GENERATE|INITIATE|TERMINATE)\b", text, re.IGNORECASE):
            self.features.append("report_writer")
        
        # Intrinsic functions
        if re.search(r"\bFUNCTION\s+\w+", text, re.IGNORECASE):
            self.features.append("intrinsic_functions")
        
        # Object COBOL
        if re.search(r"\b(CLASS-ID|METHOD-ID|INVOKE)\b", text, re.IGNORECASE):
            self.features.append("object_cobol")
    
    def calculate_complexity(self):
        """Calculate complexity score"""
        # Base complexity from structure
        self.complexity_score = len(self.paragraphs) + len(self.performs)
        
        # Add complexity for features
        complexity_features = ["goto", "cics", "embedded_sql", "redefines", "object_cobol"]
        for feature in complexity_features:
            if feature in self.features:
                self.complexity_score += 5
        
        # Add complexity for file operations
        self.complexity_score += len(self.files) * 2
        
        # Add complexity for subprograms
        self.complexity_score += len(self.calls) * 3
    
    def generate_ir(self) -> Dict:
        """Generate IR in format compatible with your system"""
        return {
            "program": self.program_id or "UNKNOWN",
            "files": self.files,
            "paragraphs": self.paragraphs,
            "performs": self.performs,
            "calls": self.calls,
            "features": self.features,
            "metadata": {
                "author": self.author,
                "date_written": self.date_written,
                "data_items_count": len(self.data_items),
                "sql_statements_count": len(self.sql_statements),
                "cics_commands_count": len(self.cics_commands),
                "copybooks_count": len(self.copy_statements),
                "complexity_score": self.complexity_score
            },
            "details": {
                "sql_types": list(set(self.sql_statements)),
                "cics_commands": list(set(self.cics_commands)),
                "copybooks": self.copy_statements
            }
        }


# HTTP Server Handler for standalone testing
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/parse":
            self.send_response(404)
            self.end_headers()
            return
        
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode('utf-8')
            data = json.loads(body)
            src_text = data.get("source", "")
            
            parser = ComprehensiveCOBOLParser()
            ir = parser.parse(src_text)
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(ir, indent=2).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))


def main():
    """Standalone server for testing"""
    parser = argparse.ArgumentParser(description="COBOL Parser Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    parser.add_argument("--port", type=int, default=9530, help="Port to listen on")
    parser.add_argument("--file", help="Parse a single COBOL file and print results")
    args = parser.parse_args()
    
    if args.file:
        # Single file parsing mode
        with open(args.file, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        
        parser = ComprehensiveCOBOLParser()
        result = parser.parse(text)
        print(json.dumps(result, indent=2))
    else:
        # Server mode
        httpd = HTTPServer((args.host, args.port), Handler)
        print(f"COBOL Parser listening on http://{args.host}:{args.port}")
        httpd.serve_forever()


if __name__ == "__main__":
    main()