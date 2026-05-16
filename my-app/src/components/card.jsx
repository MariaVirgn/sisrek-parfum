import { Link } from "react-router-dom";
import { apiFetch } from "../utils/api";
import { Delete, DeleteIcon, Edit, Trash } from "lucide-react";

export default function PerfumeCard({ item, index = 0, isEditingMode=false, canModify=false, onEdit, onDelete }) {
  const handleAddToWishlist = async (perfume) => {
      try {
        await apiFetch("/api/wishlist", {
          method: "POST",
          body: JSON.stringify({
            perfume: perfume.perfume,
            brand: perfume.brand,
            price: perfume.price,
            range: perfume.Range,
            size: perfume.size,
            accord: perfume.Accord,
            situation: perfume.situation,
            occasion: perfume.Occasion,
          }),
        });
        alert("Berhasil ditambahkan ke wishlist!");
      } catch (err) {
        alert("Gagal menambahkan ke wishlist");
      }
    };

  const formatRupiah = (value) => {
    const amount = Number(value);
    if (Number.isNaN(amount)) return "Rp -";
    return new Intl.NumberFormat("id-ID", {
      style: "currency",
      currency: "IDR",
      maximumFractionDigits: 0,
    }).format(amount).replace("Rp", "Rp ");
  };

  return (
      <div
        key={index}
        className={"min-w-[200px] min-h-[600px] group relative bg-white border border-gray-100 rounded-2xl p-6 shadow-sm hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 justify-between h-full ".concat(item.similarity? "w-[400px]" : "w-full")}
      >
        <div className='relative pb-2'>
            <img src={`http://localhost:5000/api/uploads/${item.image_file}`} alt="" className='overflow-hidden rounded-md object-cover object-center h-[300px] w-full' />
        </div>
        {/* Persentase Match */}
        {
          item && item.similarity && (
          <div className="absolute top-4 right-4">
            <span className="bg-emerald-50 text-emerald-700 border border-emerald-100 px-3 py-1 rounded-full text-xs font-bold">
              {item.similarity}% Match
            </span>
          </div>
          )
        }

        <div>
          <p className="text-[10px] uppercase tracking-[0.2em] text-gray-400 font-bold mb-1">
            {item.brand}
          </p>
          <h2 className="text-2xl font-serif font-bold text-gray-800 mb-5 group-hover:text-blue-600 transition-colors leading-tight">
            {item.perfume}
          </h2>

          {/* Info Detail Singkat */}
          <div className="grid grid-cols-2 gap-y-4 gap-x-2 border-t border-gray-50 h-[60px]">
            <div className="flex flex-col">
              <span className="text-[10px] text-gray-400 uppercase font-bold tracking-tighter">
                Aroma
              </span>
              <span className="text-sm text-gray-700 font-medium">
                {item.Accord}
              </span>
            </div>
            <div className="flex flex-col">
              <span className="text-[10px] text-gray-400 uppercase font-bold tracking-tighter">
                Mood
              </span>
              <span className="text-sm text-gray-700 font-medium">
                {item.Mood}
              </span>
            </div>
          </div>
        </div>

        {/* FOOTER CARD: Harga & Buttons */}
        <div className="mt-8 border-t border-gray-50 pt-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <span className="text-[10px] block text-gray-400 uppercase font-bold">
                Price
              </span>
              <p className="text-lg font-bold text-gray-900">
                {formatRupiah(item.price)}
              </p>
            </div>

            {/* Tombol Wishlist Ikonik */}
            {
              !canModify && (
                <button
                  onClick={() => handleAddToWishlist(item)}
                  className="p-2.5 rounded-xl bg-gray-50 text-gray-400 hover:text-red-500 hover:bg-red-50 transition-all active:scale-90 border border-gray-100"
                  title="Tambah ke Wishlist"
                >
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    className="h-6 w-6"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
                    />
                  </svg>
                </button>
              )
            }
          </div>

          {/* Tombol Lihat Detail Utama */}
          {
            canModify ? (
              <div className="grid grid-cols-2 gap-2">
                <button className="w-full flex gap-2 justify-center items-center bg-blue-600 hover:bg-blue-800 transition-all duration-75 font-bold capitalize text-white text-sm" onClick={() => onEdit(item)}><Edit width={20}/> edit</button>
                <button className="w-full flex gap-2 justify-center items-center bg-red-600 hover:bg-red-800 font-bold capitalize text-white text-sm" onClick={() => onDelete(item.id)}><Trash width={20} />delete</button>
              </div>
            ): (
              <Link
                to={`/parfum/${item.id}`}
                className="block w-full bg-black text-white text-center py-3 rounded-md text-sm font-bold hover:text-white transition-all active:scale-95 shadow-lg shadow-black/10"
              >
                Lihat Detail
              </Link>
            )
          }

          {/* tombol akan tampil jika dapat dimodifikasi */}
        </div>
      </div>
  );
}