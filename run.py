"""Run the trusted notebook in a fresh IPython process, without a network kernel."""
import os
from pathlib import Path
import nbformat as nb
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    os.chdir(root)
    os.environ['OPENBLAS_NUM_THREADS'] = '1'
    os.environ['MPLBACKEND'] = 'Agg'
    book = nb.read('UK_Lung_Deaths_Review.ipynb', as_version=4)
    shell = InteractiveShell.instance()
    number = 0
    for cell in book.cells:
        if cell.cell_type != 'code':
            continue
        number += 1
        with capture_output() as captured:
            result = shell.run_cell(cell.source)
        result.raise_error()
        cell.execution_count = number
        for name in ['stdout','stderr']:
            text = getattr(captured,name)
            if text:
                cell.outputs.append(nb.v4.new_output('stream',name=name,text=text))
        for item in captured.outputs:
            cell.outputs.append(nb.v4.new_output('display_data',data=item.data,metadata=item.metadata))
    nb.validate(book)
    nb.write(book,'executed.ipynb')
