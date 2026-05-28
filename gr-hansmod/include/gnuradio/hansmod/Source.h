/* -*- c++ -*- */
/*
 * Copyright 2025 gr-hansmod author.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_HANSMOD_SOURCE_H
#define INCLUDED_HANSMOD_SOURCE_H

#include <gnuradio/hansmod/api.h>
#include <gnuradio/sync_block.h>

namespace gr {
namespace hansmod {

/*!
 * \brief <+description of block+>
 * \ingroup hansmod
 *
 */
class HANSMOD_API Source : virtual public gr::sync_block
{
public:
    typedef std::shared_ptr<Source> sptr;

    /*!
     * \brief Return a shared_ptr to a new instance of hansmod::Source.
     *
     * To avoid accidental use of raw pointers, hansmod::Source's
     * constructor is in a private implementation
     * class. hansmod::Source::make is the public interface for
     * creating new instances.
     */
    static sptr make();
};

} // namespace hansmod
} // namespace gr

#endif /* INCLUDED_HANSMOD_SOURCE_H */
