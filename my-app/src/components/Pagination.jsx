import React from 'react'

function Pagination({currentPage, totalPage, setCurrentPage}) {
    const pageSize = 5;
    const startPage = Math.floor((currentPage - 1) / pageSize) * pageSize + 1;
    const endPage = Math.min(startPage + pageSize - 1, totalPage);

    const pages = Array.from(
                        { length: endPage - startPage + 1 },
                        (_, i) => startPage + i
                    );
    
  return (
    <div className='flex justify-between mt-5'>
        <button disabled={currentPage === 1} onClick={() => setCurrentPage(currentPage - 1)}>
            Prev
        </button>
        <div className='flex gap-2'>
            {endPage < totalPage && (
                <button disabled={currentPage === 1} onClick={() => setCurrentPage(startPage - 1)} className="bg-transparent text-black text-sm disabled:text-gray-500 disabled:outline-0">
                {"<<"}
                </button>
            )}
            {pages.length >= 0 ? pages.map( (p) => 
                {
                    return (
                        <button key={p} onClick={() => setCurrentPage(p)} className={'hover:bg-black text-black hover:text-white border border-black px-5 py-3  '.concat((p) === currentPage? "bg-black text-white" : " bg-white")}>
                            {p}
                        </button>
                    )
                }
            ) : <h2 className='text-xl text-black'>Loading...</h2>
            }
            {endPage < totalPage && (
                <button disabled={currentPage === totalPage} onClick={() => setCurrentPage(endPage + 1)} className="bg-transparent text-black text-sm disabled:text-gray-500">
                {">>"}
                </button>
            )}
        </div>
        <button disabled={currentPage === totalPage} onClick={() => setCurrentPage(currentPage + 1)}>
            Next
        </button>
    </div>
  )
}

export default Pagination