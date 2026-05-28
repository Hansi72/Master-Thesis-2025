/* -*- c++ -*- */
/*
 * Copyright 2025 Hans Trygve Rørlien.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_HANSMOD_RELAYSIMULATED_H
#define INCLUDED_HANSMOD_RELAYSIMULATED_H

#include <gnuradio/block.h>
#include <gnuradio/hansmod/api.h>

namespace gr {
namespace hansmod {

/*!
 * \brief <+description of block+>
 * \ingroup hansmod
 *
 */
class HANSMOD_API RelaySimulated : virtual public gr::block
{
public:
    typedef std::shared_ptr<RelaySimulated> sptr;

    /*!
     * \brief Return a shared_ptr to a new instance of hansmod::RelaySimulated.
     *
     * To avoid accidental use of raw pointers, hansmod::RelaySimulated's
     * constructor is in a private implementation
     * class. hansmod::RelaySimulated::make is the public interface for
     * creating new instances.
     */
    static sptr make();
};

} // namespace hansmod
} // namespace gr

#endif /* INCLUDED_HANSMOD_RELAYSIMULATED_H */
