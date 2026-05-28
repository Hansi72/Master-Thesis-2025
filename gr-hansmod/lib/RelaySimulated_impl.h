/* -*- c++ -*- */
/*
 * Copyright 2025 Hans Trygve Rørlien.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_HANSMOD_RELAYSIMULATED_IMPL_H
#define INCLUDED_HANSMOD_RELAYSIMULATED_IMPL_H

#include <gnuradio/hansmod/RelaySimulated.h>

namespace gr {
namespace hansmod {

class RelaySimulated_impl : public RelaySimulated
{
private:
    // Nothing to declare in this block.

public:
    RelaySimulated_impl();
    ~RelaySimulated_impl();

    // Where all the action really happens
    void forecast(int noutput_items, gr_vector_int& ninput_items_required);

    int general_work(int noutput_items,
                     gr_vector_int& ninput_items,
                     gr_vector_const_void_star& input_items,
                     gr_vector_void_star& output_items);
};

} // namespace hansmod
} // namespace gr

#endif /* INCLUDED_HANSMOD_RELAYSIMULATED_IMPL_H */
