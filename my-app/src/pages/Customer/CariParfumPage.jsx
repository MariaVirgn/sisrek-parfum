import React, { useState, useEffect } from 'react';
import { apiFetch } from '../../utils/api.js';
import PerfumeCard from '../../components/card.jsx';
import Pagination from '../../components/pagination.jsx';
import { Cross } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import Swal from 'sweetalert2';

function CariParfumPage() {
    const [perfumes, setPerfumes] = useState([]);
    const [totalPage, setTotalPage] = useState(0);
    const [currentPage, setCurrentPage] = useState(0);
    
    const [filters, setFilters] = useState({
        Accord: null,
        gender: null,
        situation: null,
        Occasion: null,
        price_range: null,
        size: null
    });

    
    const navigate = useNavigate();

    const filterOptions = {
        Accord: ["Citrus", "Floral", "Aquatic", "Oriental", "Spicy", "Woody", "Fruity", "Fresh", "Sweet"],
        gender: ["Male", "Female", "Unisex"],
        situation: ["Day", "Night", "Versatile"],
        Occasion: [
            "Office", "Daily", "Formal Event", "Night Out", 
            "Relaxing", "Romantic Date", "Outdoor", "Daily Outdoor", "Casual Day"
        ],
        range: [
            { label: "Basic", info: "41,5K - 155K", value: "basic" },
            { label: "Classic", info: "155,1K - 210K", value: "classic" },
            { label: "Premium", info: "210,1K - 251,1K", value: "premium" },
            { label: "Luxury", info: "251,2K - 349K", value: "luxury" },
            { label: "Elite", info: "> 349,1K", value: "elite" }
        ]
    };

    const updateFilter = (key, value) => {
        setFilters(prev => {
            // Jika key adalah 'range', kita targetkan ke state 'price_range'
            const targetKey = key === 'range' ? 'price_range' : key;
            const isSame = prev[targetKey] === value;
            const nextValue = isSame ? null : value;

            // Toast sukses hanya untuk filter non-harga agar tidak mengganggu
            if (nextValue && key !== 'range') {
                Swal.fire({
                    toast: true,
                    position: 'top-end',
                    icon: 'success',
                    title: `${key}: ${nextValue}`,
                    showConfirmButton: false,
                    timer: 800
                });
            }

            return { ...prev, [targetKey]: nextValue };
        });
        setCurrentPage(0);
    };

    const resetFilters = () => {
        setFilters({ Accord: null, gender: null, situation: null, Occasion: null, price_range: null, size: null });
        setCurrentPage(0);
    };

    useEffect(() => {
        const fetchData = async () => {
            try {
                const queryParams = new URLSearchParams();
                queryParams.set('page', currentPage);

                Object.entries(filters).forEach(([key, value]) => {
                    if (value !== null) {
                        queryParams.set(key, value);
                    }
                });

                const result = await apiFetch(`/api/perfume?${queryParams.toString()}`);

                if (result && result.data) {
                    setPerfumes(result.data);
                    setTotalPage(result.pages);
                    setCurrentPage(result.current_page);
                }
            } catch (e) {
                if (e.message === "Unauthorized") {
                    Swal.fire({ icon: 'error', title: 'Sesi Berakhir', text: 'Silakan login kembali.' })
                        .then(() => navigate("/login"));
                }
            }
        };

        fetchData();
    }, [currentPage, filters, navigate]);

    return (
        <main className='mt-6 px-6 pb-20 bg-white'>
            <h1 className="text-4xl font-serif text-center text-black mb-10">
                Temukan Parfum Impianmu
            </h1>

            <section className="max-w-7xl mx-auto border-[0.5px] border-gray-200 rounded-md p-6 bg-white shadow-sm">
                <div className='grid grid-cols-1 md:grid-cols-2 gap-x-12 gap-y-8 mb-10'>
                    
                    {["Accord", "gender", "situation", "Occasion"].map((category) => (
                        <div key={category}>
                            <p className='text-black font-semibold mb-3 capitalize'>{category}</p>
                            <div className='flex flex-wrap gap-2'>
                                {filterOptions[category].map((option) => (
                                    <button 
                                        key={option}
                                        onClick={() => updateFilter(category, option)}
                                        className={`px-4 py-1.5 rounded-full border text-xs transition-all ${
                                            filters[category] === option 
                                            ? "bg-black text-white border-black" 
                                            : "bg-transparent text-gray-600 border-gray-300 hover:border-black"
                                        }`}
                                    >
                                        {option}
                                    </button>
                                ))}
                            </div>
                        </div>
                    ))}

                    {/* Section Price Range */}
                    <div className="md:col-span-2 border-t pt-8 mt-4">
                        <p className='text-black font-semibold mb-4'>Budget (Price Range)</p>
                        <div className='grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3'>
                            {filterOptions.range.map((item) => (
                                <button 
                                    key={item.value}
                                    onClick={() => updateFilter("range", item.value)}
                                    className={`flex flex-col items-center justify-center p-3 rounded-md border transition-all ${
                                        filters.price_range === item.value 
                                        ? "bg-black text-white border-black shadow-md" 
                                        : "bg-white text-gray-700 border-gray-200 hover:border-black shadow-sm"
                                    }`}
                                >
                                    <span className="font-bold text-sm">{item.label}</span>
                                    <span className={`text-[10px] mt-1 ${filters.price_range === item.value ? "text-gray-300" : "text-gray-400"}`}>
                                        ({item.info})
                                    </span>
                                </button>
                            ))}
                        </div>
                    </div>
                </div>

                {Object.values(filters).some(v => v !== null) && (
                    <button
                        className='flex items-center gap-2 text-red-600 font-medium text-xs mb-10 hover:underline'
                        onClick={resetFilters}
                    >
                        <Cross className='rotate-45' width={14} /> RESET SEMUA FILTER
                    </button>
                )}

                <div className='grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-8'>
                    {perfumes.length > 0 ? (
                        perfumes.map((item, index) => <PerfumeCard key={index} item={item} />)
                    ) : (
                        <div className="col-span-full text-center py-20 text-gray-400 italic">
                            Tidak ada parfum yang cocok. Coba ubah filter Anda.
                        </div>
                    )}
                </div>

                <div className="mt-12">
                    <Pagination currentPage={currentPage} totalPage={totalPage} setCurrentPage={setCurrentPage} />
                </div>
            </section>
        </main>
    );
}

export default CariParfumPage;